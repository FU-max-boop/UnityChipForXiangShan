# coding=utf8
# ***************************************************************************************
# This project is licensed under Mulan PSL v2.
# You can use this software according to the terms and conditions of the Mulan PSL v2.
# You may obtain a copy of Mulan PSL v2 at:
#          http://license.coscl.org.cn/MulanPSL2
#
# THIS SOFTWARE IS PROVIDED ON AN "AS IS" BASIS, WITHOUT WARRANTIES OF ANY KIND,
# EITHER EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO NON-INFRINGEMENT,
# MERCHANTABILITY OR FIT FOR A PARTICULAR PURPOSE.
#
# See the Mulan PSL v2 for more details.
# **************************************************************************************/


from pathlib import Path
import re
import shutil
import subprocess

from comm import get_all_rtl_files
from comm.export_dut import picker_export


TARGET_NAME = "RAS"

_EXPECTED_ASSERTION_FILE = "RASStack.sv"
_RECOVERY_MARKER = "assert(false.B) //assert at current module for better error location"
_EXPECTED_RECOVERY_FWRITE = (
    "$fwrite(32'h80000002, \"Assertion failed\\n    at LogUtils.scala:126 "
    + _RECOVERY_MARKER
    + "\\n\");"
)
_LINE_DIRECTIVE = re.compile(r'^`line\s+\d+\s+"([^"]+)"')


def _preprocess_assertion_gates(rtl_files, gate_value):
    if not rtl_files:
        raise RuntimeError("Cannot inventory RAS assertion gates without RTL files")
    verilator = shutil.which("verilator")
    if not verilator:
        raise RuntimeError("verilator is required to inventory RAS assertion gates")

    command = [
        verilator,
        "-E",
    ]
    if gate_value is not None:
        command.extend([
            f"-DASSERT_VERBOSE_COND={gate_value}",
            f"-DSTOP_COND={gate_value}",
        ])
    command.extend(str(path) for path in rtl_files)
    result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if result.returncode:
        raise RuntimeError(
            "Failed to preprocess the RAS RTL assertion scope: "
            + result.stderr[-2000:]
        )
    return result.stdout


def _validate_preprocessed_assertion_scope(enabled_rtl, disabled_rtl):
    enabled_lines = enabled_rtl.splitlines()
    disabled_lines = disabled_rtl.splitlines()
    different_lines = [
        index
        for index, (enabled, disabled) in enumerate(zip(enabled_lines, disabled_lines))
        # Verilator leaves a different number of spaces behind when an
        # `ifdef branch selects a command-line macro instead of the generated
        # default.  Whitespace-only lines have no Verilog meaning; every
        # non-empty difference remains part of the fail-closed inventory.
        if (enabled if enabled.strip() else "")
        != (disabled if disabled.strip() else "")
    ]
    marker_lines = [
        index for index, line in enumerate(enabled_lines) if _RECOVERY_MARKER in line
    ]

    marker_line = marker_lines[0] if len(marker_lines) == 1 else -1
    source_file = None
    if marker_line >= 0:
        for line in reversed(enabled_lines[:marker_line + 1]):
            match = _LINE_DIRECTIVE.match(line)
            if match:
                source_file = Path(match.group(1)).name
                break

    expected_differences = [marker_line - 1, marker_line + 1] if marker_line >= 1 else []
    scope_matches = (
        len(enabled_lines) == len(disabled_lines)
        and different_lines == expected_differences
        and marker_line >= 2
        and marker_line + 4 < len(enabled_lines)
        and enabled_lines[marker_line - 2].strip() == "if (_GEN_13 & ~reset) begin"
        and enabled_lines[marker_line - 1].strip() == "if (1)"
        and disabled_lines[marker_line - 1].strip() == "if ((0))"
        and enabled_lines[marker_line].strip() == _EXPECTED_RECOVERY_FWRITE
        and enabled_lines[marker_line + 1].strip() == "if (1)"
        and disabled_lines[marker_line + 1].strip() == "if ((0))"
        and enabled_lines[marker_line + 2].strip() == "assert(1'b0);"
        and enabled_lines[marker_line + 3].strip() == "end"
        and enabled_lines[marker_line + 4].strip() == "end"
        and source_file == _EXPECTED_ASSERTION_FILE
    )
    if not scope_matches:
        raise RuntimeError(
            "Refusing to gate RAS assertion side effects: Verilator preprocessing "
            "did not isolate exactly the known recovery block "
            f"(different lines={different_lines}, marker lines={marker_lines}, "
            f"source={source_file}, enabled lines={len(enabled_lines)}, "
            f"disabled lines={len(disabled_lines)})"
        )


def _assert_expected_recovery_assertion_scope(rtl_files):
    """Fail closed unless the flags alter only the known recovery block."""
    enabled_rtl = _preprocess_assertion_gates(rtl_files, None)
    disabled_rtl = _preprocess_assertion_gates(rtl_files, 0)
    _validate_preprocessed_assertion_scope(enabled_rtl, disabled_rtl)


def build(cfg):
    # KMH22-397 exercises RASStack's fail-soft recovery after its speculative
    # pointer gets more than two entries ahead of the committed pointer.  The
    # RTL intentionally reports that recovery condition through XSError.  The
    # flags below are global to this compile closure, so inventory every gate
    # consumption first and refuse to build if the known single block changes.
    _assert_expected_recovery_assertion_scope(get_all_rtl_files(TARGET_NAME, cfg))
    return picker_export(
        TARGET_NAME,
        cfg,
        vflags="-DASSERT_VERBOSE_COND=0;-DSTOP_COND=0",
    )


def line_coverage_files(cfg):
    return ["RAS.v", "RASStack.sv"]
