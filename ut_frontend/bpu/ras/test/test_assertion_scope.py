import pytest

from scripts import build_ut_frontend_bpu_ras as build_module


RECOVERY_MARKER = "assert(false.B) //assert at current module for better error location"


def preprocessed(gate_expression, source="RASStack.sv", extra="", marker=RECOVERY_MARKER):
    return f'''`line 1 "/tmp/{source}" 1
module RASStack;
  always @(posedge clock) begin
    if (_GEN_13 & ~reset) begin
      if ({gate_expression})
        $fwrite(32'h80000002, "Assertion failed\\n    at LogUtils.scala:126 {marker}\\n");
      if ({gate_expression})
        assert(1'b0);
    end
  end
{extra}endmodule
'''


def test_accepts_exactly_the_known_preprocessed_recovery_block():
    build_module._validate_preprocessed_assertion_scope(
        preprocessed(1),
        preprocessed("(0)"),
    )


def test_accepts_whitespace_only_macro_header_differences():
    build_module._validate_preprocessed_assertion_scope(
        "     \n" + preprocessed(1),
        "    \n" + preprocessed("(0)"),
    )


def test_rejects_an_extra_gate_after_macro_expansion():
    enabled = preprocessed(1, extra="if ((1)) assert(foo);\n")
    disabled = preprocessed("(0)", extra="if ((0)) assert(foo);\n")

    with pytest.raises(RuntimeError, match="did not isolate exactly"):
        build_module._validate_preprocessed_assertion_scope(enabled, disabled)


def test_rejects_a_definedness_side_effect_from_the_global_flag():
    enabled = preprocessed(1, extra="assert(foo);\n")
    disabled = preprocessed("(0)")

    with pytest.raises(RuntimeError, match="did not isolate exactly"):
        build_module._validate_preprocessed_assertion_scope(enabled, disabled)


def test_rejects_an_assertion_failure_action_hidden_after_the_stop_gate():
    failure_action = '''assert(1'b0);
      else begin
        assert(foo);
      end'''
    enabled = preprocessed(1).replace("assert(1'b0);", failure_action)
    disabled = preprocessed("(0)").replace("assert(1'b0);", failure_action)

    with pytest.raises(RuntimeError, match="did not isolate exactly"):
        build_module._validate_preprocessed_assertion_scope(enabled, disabled)


def test_rejects_an_assertion_hidden_in_a_fwrite_argument():
    call_with_side_effect = (
        build_module._EXPECTED_RECOVERY_FWRITE[:-2] + ", extra());"
    )
    function = (
        "function automatic int extra();\n"
        "  assert(foo);\n"
        "  return 0;\n"
        "endfunction\n"
    )
    enabled = preprocessed(1, extra=function).replace(
        build_module._EXPECTED_RECOVERY_FWRITE,
        call_with_side_effect,
    )
    disabled = preprocessed("(0)", extra=function).replace(
        build_module._EXPECTED_RECOVERY_FWRITE,
        call_with_side_effect,
    )

    with pytest.raises(RuntimeError, match="did not isolate exactly"):
        build_module._validate_preprocessed_assertion_scope(enabled, disabled)


def test_rejects_a_recovery_block_expanded_twice():
    enabled = preprocessed(1) + preprocessed(1)
    disabled = preprocessed("(0)") + preprocessed("(0)")

    with pytest.raises(RuntimeError, match="did not isolate exactly"):
        build_module._validate_preprocessed_assertion_scope(enabled, disabled)


def test_rejects_a_spoofed_marker_outside_the_changed_gates():
    enabled = preprocessed(1, marker="different assertion") + f'$display("{RECOVERY_MARKER}");\n'
    disabled = preprocessed("(0)", marker="different assertion") + f'$display("{RECOVERY_MARKER}");\n'

    with pytest.raises(RuntimeError, match="did not isolate exactly"):
        build_module._validate_preprocessed_assertion_scope(enabled, disabled)


def test_rejects_a_changed_recovery_marker():
    with pytest.raises(RuntimeError, match="did not isolate exactly"):
        build_module._validate_preprocessed_assertion_scope(
            preprocessed(1, marker="different assertion"),
            preprocessed("(0)", marker="different assertion"),
        )


def test_rejects_the_right_block_from_an_unexpected_source():
    with pytest.raises(RuntimeError, match="source=Other.sv"):
        build_module._validate_preprocessed_assertion_scope(
            preprocessed(1, source="Other.sv"),
            preprocessed("(0)", source="Other.sv"),
        )


def test_rejects_mismatched_preprocessor_output_lengths():
    with pytest.raises(RuntimeError, match="did not isolate exactly"):
        build_module._validate_preprocessed_assertion_scope(
            preprocessed(1),
            preprocessed("(0)") + "extra line\n",
        )


def test_preprocessor_fails_closed_without_verilator(monkeypatch):
    monkeypatch.setattr(build_module.shutil, "which", lambda _name: None)

    with pytest.raises(RuntimeError, match="verilator is required"):
        build_module._preprocess_assertion_gates(["RAS.sv"], 1)


def test_preprocessor_fails_closed_without_rtl_files():
    with pytest.raises(RuntimeError, match="without RTL files"):
        build_module._preprocess_assertion_gates([], 1)


@pytest.mark.parametrize("export_result", [True, False])
def test_build_validates_scope_before_export_and_preserves_result(
    monkeypatch, export_result
):
    cfg = object()
    rtl_files = ["RAS.v", "RASStack.sv"]
    calls = []

    def get_all_rtl_files(target, received_cfg):
        calls.append(("discover", target, received_cfg))
        return rtl_files

    def validate_scope(received_files):
        calls.append(("validate", received_files))

    def picker_export(target, received_cfg, *, vflags):
        calls.append(("export", target, received_cfg, vflags))
        return export_result

    monkeypatch.setattr(build_module, "get_all_rtl_files", get_all_rtl_files)
    monkeypatch.setattr(
        build_module, "_assert_expected_recovery_assertion_scope", validate_scope
    )
    monkeypatch.setattr(build_module, "picker_export", picker_export)

    assert build_module.build(cfg) is export_result
    assert calls == [
        ("discover", "RAS", cfg),
        ("validate", rtl_files),
        ("export", "RAS", cfg, "-DASSERT_VERBOSE_COND=0;-DSTOP_COND=0"),
    ]


def test_build_does_not_export_when_scope_validation_fails(monkeypatch):
    def reject_scope(_rtl_files):
        raise RuntimeError("assertion scope changed")

    monkeypatch.setattr(
        build_module, "get_all_rtl_files", lambda _target, _cfg: ["RAS.v"]
    )
    monkeypatch.setattr(
        build_module, "_assert_expected_recovery_assertion_scope", reject_scope
    )
    monkeypatch.setattr(
        build_module,
        "picker_export",
        lambda *_args, **_kwargs: pytest.fail("export must remain fail-closed"),
    )

    with pytest.raises(RuntimeError, match="assertion scope changed"):
        build_module.build(object())
