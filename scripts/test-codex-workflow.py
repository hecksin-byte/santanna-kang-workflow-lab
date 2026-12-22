"""Offline fixtures. No model calls, paper records, or real shell actions from event payloads."""
import json
import os
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SYNC = runpy.run_path(str(ROOT / "scripts/sync-codex.py"))
BRIDGE = runpy.run_path(str(ROOT / "scripts/codex-hook.py"))


class SharedWorkflow(unittest.TestCase):
    def test_installed(self):
        SYNC["sync"](ROOT)
        source = ROOT / ".claude/skills"
        alias = ROOT / ".agents/skills"
        self.assertEqual({p.parent.name for p in source.glob("*/SKILL.md")},
                         {p.parent.name for p in alias.glob("*/SKILL.md")})
        for s in source.glob("*/SKILL.md"):
            self.assertTrue(s.samefile(alias / s.parent.name / "SKILL.md"))
        if sys.version_info >= (3, 11):
            import tomllib
            for path in (ROOT / ".codex/agents").glob("*.toml"):
                role = tomllib.loads(path.read_text(encoding="utf-8"))
                self.assertEqual(path.stem, role["name"])
                self.assertIn(f".claude/agents/{path.stem}.md", role["developer_instructions"])

    def test_paper_entry_contract(self):
        # Check the written contract. This does not measure model compliance.
        guide = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("CLAUDE.md", guide)
        self.assertIn("staged-analysis.md", guide)
        general = (ROOT / ".agents/skills/data-analysis/SKILL.md").read_text(encoding="utf-8")
        handoff = general.index("Stop first")
        self.assertLess(handoff, general.index("Run an end-to-end"))
        for name in SYNC["STAGED"]:
            self.assertIn(name, general[handoff:general.index("Run an end-to-end")])
            skill = (ROOT / ".agents/skills" / name / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn("staged-analysis.md", skill)
        policy = (ROOT / ".agents/rules/staged-analysis.md").read_text(encoding="utf-8")
        for contract in ("Proxy answers pass no gate", "any change is a new bundle",
                         "The user writes first", "While the user is away"):
            self.assertIn(contract, policy)

    def test_alias_and_conflict(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            for d in SYNC["ALIASES"]:
                (root / ".claude" / d).mkdir(parents=True)
            (root / ".agents").mkdir()
            for d in SYNC["ALIASES"]:
                src, dest = root / ".claude" / d, root / ".agents" / d
                dest.symlink_to(Path("../.claude") / d, target_is_directory=True)
                (src / "sample").write_text("Claude")
                self.assertEqual("Claude", (dest / "sample").read_text())
                (dest / "sample").write_text("Codex")
                self.assertEqual("Codex", (src / "sample").read_text())
            self.assertFalse(any("symlink" in s for s in SYNC["check_layout"](root)))
            (root / ".agents/skills").unlink()
            (root / ".agents/skills").mkdir()
            self.assertTrue(any("symlink" in s for s in SYNC["check_layout"](root)))
            self.assertEqual("Codex", (root / ".claude/skills/sample").read_text())

    def test_metadata_drift(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            for name in ("AGENTS.md", "CLAUDE.md", "scripts/codex-hook.py", ".claude/settings.json",
                         ".claude/rules/staged-analysis.md", ".claude/rules/python-code-conventions.md",
                         ".claude/agents/editor.md", *[f".claude/skills/{s}/SKILL.md" for s in SYNC["STAGED"]]):
                (root / name).parent.mkdir(exist_ok=True, parents=True)
                shutil.copyfile(ROOT / name, root / name)
            shutil.copytree(ROOT / ".claude/hooks", root / ".claude/hooks")
            (root / ".claude/references").mkdir()
            (root / ".agents").mkdir()
            for name in SYNC["ALIASES"]:
                (root / ".agents" / name).symlink_to(Path("../.claude") / name, target_is_directory=True)
            SYNC["sync"](root, True)
            role = root / ".claude/agents/editor.md"
            body = role.read_text(encoding="utf-8")
            role.write_text(body.replace("description: ", "description: Revised "), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Stale.*editor.toml"):
                SYNC["sync"](root)
            role.write_text(body, encoding="utf-8")
            target = root / ".codex/hooks.json"
            target.write_text("local edit")
            with self.assertRaisesRegex(ValueError, "Preserving local edits"):
                SYNC["sync"](root, True)
            self.assertEqual("local edit", target.read_text())


class EventAdapter(unittest.TestCase):
    def event(self, name, tool, command, phase="PreToolUse", root=ROOT, **environment):
        event = dict(tool_name=tool, hook_event_name=phase, cwd=str(root),
                     tool_input={"command": command}, session_id="workflow-test")
        result = subprocess.run([sys.executable, "-I", "-X", "utf8", str(root / "scripts/codex-hook.py"), name],
                                input=json.dumps(event), capture_output=True, encoding="utf-8", cwd=root,
                                env=dict(os.environ, **environment), check=True, timeout=15)
        return json.loads(result.stdout or "{}").get("hookSpecificOutput", {})

    def test_shell_guards(self):
        for hook, payload in (("git-guardrails.py", "git reset --hard"),
                              ("issue-guard.py", "gh issue create --title test --body test"),
                              ("root-of-trust-guard.py", "rm .claude/settings.json")):
            with self.subTest(hook=hook):
                self.assertEqual("deny", self.event(hook, "Bash", payload).get("permissionDecision"))
                self.assertEqual({}, self.event(hook, "Bash", "git status"))

    def test_patch_paths_and_denial(self):
        patch = ("*** Begin Patch\n*** Add File: notes.md\n+ok\n*** Update File: old.py\n"
                 "*** Move to: scripts/자료.py\n@@\n-abc\n+path = '/home/fixture/data'\n*** End Patch")
        events = list(BRIDGE["patch_events"]({"tool_input": {"command": patch}, "cwd": str(ROOT)}))
        self.assertEqual(["notes.md", "old.py", "자료.py"],
                         [Path(e["tool_input"]["file_path"]).name for e in events])
        self.assertEqual("deny", self.event("git-guardrails.py", "apply_patch", patch,
                                            CLAUDE_STRICT_PATHS="1").get("permissionDecision"))
        clean = patch.replace("/home/fixture/data", "data/raw")
        self.assertEqual({}, self.event("git-guardrails.py", "apply_patch", clean, CLAUDE_STRICT_PATHS="1"))

    def test_post_patch_claim(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for script in ("scripts/codex-hook.py", ".claude/hooks/claim-reconcile.py"):
                (root / script).parent.mkdir(parents=True)
                shutil.copyfile(ROOT / script, root / script)
            folder = root / "quality_reports/passports"
            folder.mkdir(parents=True)
            (folder / "fixture.yaml").write_text("- id: T1\n  source_file: scripts/R/table.R\n")
            event = self.event("claim-reconcile.py", "apply_patch",
                               "*** Begin Patch\n*** Update File: scripts/R/table.R\n@@\n+x\n*** End Patch",
                               "PostToolUse", root, HOME=tmp, USERPROFILE=tmp)
            self.assertIn("scripts/R/table.R", event["additionalContext"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
