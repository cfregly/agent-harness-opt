import sys
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from scripts.build_product_coach_skill_target import (  # noqa: E402
    LIVE_CASE_IDS,
    _build_live_spec,
    _build_matrix,
    _case,
    _expected_args,
    _host_skill_name,
    _run_large_json_command,
    _tool_name,
)


class BuildProductCoachSkillTargetScriptTests(unittest.TestCase):
    def test_tool_names_keep_product_unprefixed_and_namespace_dependencies(self):
        self.assertEqual("product_status", _tool_name("product", "product-status"))
        self.assertEqual("pm_method", _tool_name("product", "pm-method"))
        self.assertEqual("gstack_investigate", _tool_name("gstack", "gstack-investigate"))

    def test_case_preserves_boundary_and_argument_evidence(self):
        case = _case(
            "technical-only",
            "Debug the failure only.",
            "gstack_investigate",
            ("product_build",),
            "direct_dependency",
            ["gstack_investigate", "product_build"],
        )

        self.assertEqual(["gstack_investigate"], case["expected_tools"])
        self.assertEqual(["product_build"], case["forbidden_tools"])
        self.assertEqual("direct_dependency", case["check_family"])
        self.assertIn("request", case["expected_args_contains"])

    def test_memory_argument_checks_use_native_gbrain_fields(self):
        self.assertEqual(
            {"slug": "projects/onboarding-decision"},
            _expected_args("gbrain_get_page", "Read the page."),
        )
        self.assertEqual({}, _expected_args("gbrain_run_doctor", "Check health."))

    def test_matrix_value_bar_proves_structure_and_keeps_live_limit_explicit(self):
        matrix = _build_matrix([], {"target_surface": "test"})
        value_bar = matrix["value_bar"]

        self.assertEqual("matrix_coverage.boundary_surface_score", value_bar["metric"])
        self.assertEqual(0.95, value_bar["baseline"]["score"])
        self.assertEqual(1.0, value_bar["candidate"]["score"])
        self.assertTrue(value_bar["adversarial_review"]["failed_to_disprove"])
        self.assertIn("usage limit", matrix["live_evidence"]["cross_provider_status"])
        self.assertEqual(
            {"passed": 25, "executed": 25, "provider_blocked": 13, "planned": 38},
            matrix["live_evidence"]["codex_cases"],
        )
        self.assertEqual(
            {"direct_pm_skills_before": 68, "compact_pm_router_after": 1},
            matrix["live_evidence"]["catalog_compaction"],
        )

    def test_large_json_command_uses_a_complete_non_pipe_capture(self):
        payload = _run_large_json_command([
            sys.executable,
            "-c",
            "import json; print(json.dumps({'value': 'x' * 5000}))",
        ])
        self.assertEqual(5000, len(payload["value"]))

    def test_live_spec_covers_every_documented_natural_language_route(self):
        spec = _build_live_spec()

        self.assertEqual(len(LIVE_CASE_IDS), len(spec["cases"]))
        self.assertEqual(len(LIVE_CASE_IDS), len({case["name"] for case in spec["cases"]}))
        self.assertGreaterEqual(len(spec["cases"]), 38)
        selected = {case["required_marker_template"].removeprefix("SELECTED_SKILL ") for case in spec["cases"]}
        self.assertTrue({
            "product",
            "product-frame",
            "product-discover",
            "product-strategy",
            "product-outcomes",
            "product-bets",
            "product-validate",
            "product-spec",
            "product-build",
            "product-launch",
            "product-measure",
            "product-learn",
            "product-retro",
            "product-status",
            "product-review",
            "product-methodology",
            "pm-method",
            "investigate",
            "spec",
            "review",
            "qa",
            "ship",
            "land-and-deploy",
            "canary",
        }.issubset(selected))
        for case in spec["cases"]:
            self.assertNotIn("$product", case["prompt_template"])
            self.assertNotIn("/product", case["prompt_template"])
            self.assertNotIn("$pm-method", case["prompt_template"])
            self.assertNotIn("/pm-method", case["prompt_template"])

    def test_host_skill_name_maps_matrix_owners_to_installed_names(self):
        self.assertEqual("product-launch", _host_skill_name("product_launch"))
        self.assertEqual("pm-method", _host_skill_name("pm_method"))
        self.assertEqual("land-and-deploy", _host_skill_name("gstack_land_and_deploy"))


if __name__ == "__main__":
    unittest.main()
