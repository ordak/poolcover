"""Bazel macro wrapping PlatformIO for ESP32 firmware targets."""

load("@rules_shell//shell:sh_binary.bzl", "sh_binary")

def pio_firmware(name, env, srcs, platformio_ini = "platformio.ini"):
    """Defines Bazel build, upload, and monitor targets for a PlatformIO project.

    Generates:
      - `:<name>` (produces `<name>.bin`) — builds firmware via `pio run`
      - `:<name>_upload` — flashes the connected device via `pio run -t upload`
      - `:<name>_monitor` — opens serial monitor via `pio device monitor`
    """
    pkg = native.package_name()
    all_srcs = [platformio_ini] + srcs

    native.genrule(
        name = name,
        srcs = all_srcs,
        outs = [name + ".bin"],
        local = True,
        cmd = """
set -euo pipefail
PIO_BIN="$$(command -v pio || echo "$$HOME/.local/bin/pio")"
if [ ! -x "$$PIO_BIN" ]; then
    echo "ERROR: PlatformIO ('pio') not found in PATH or $$HOME/.local/bin/pio" >&2
    exit 1
fi

STAGE="$(@D)/_pio_stage_{name}"
rm -rf "$$STAGE"
mkdir -p "$$STAGE"

for f in $(SRCS); do
    rel="$${{f#{pkg}/}}"
    mkdir -p "$$STAGE/$$(dirname "$$rel")"
    cp "$$f" "$$STAGE/$$rel"
done

LIBDEPS_DIR="$${{HOME}}/.platformio/bazel_libdeps/{safe_pkg}_{name}"
mkdir -p "$$LIBDEPS_DIR"

PLATFORMIO_LIBDEPS_DIR="$$LIBDEPS_DIR" "$$PIO_BIN" run -d "$$STAGE" -e {env}
cp "$$STAGE/.pio/build/{env}/firmware.bin" "$@"
""".format(
            name = name,
            pkg = pkg,
            safe_pkg = pkg.replace("/", "_"),
            env = env,
        ),
    )

    native.genrule(
        name = name + "_upload_script",
        outs = [name + "_upload.sh"],
        executable = True,
        cmd = """cat << 'EOF' > "$@"
#!/usr/bin/env bash
set -euo pipefail
PIO_BIN="$$(command -v pio || echo "$$HOME/.local/bin/pio")"
exec "$$PIO_BIN" run -d "$$BUILD_WORKSPACE_DIRECTORY/{pkg}" -e {env} -t upload "$$@"
EOF
chmod +x "$@"
""".format(pkg = pkg, env = env),
    )

    sh_binary(
        name = name + "_upload",
        srcs = [":" + name + "_upload_script"],
    )

    native.genrule(
        name = name + "_monitor_script",
        outs = [name + "_monitor.sh"],
        executable = True,
        cmd = """cat << 'EOF' > "$@"
#!/usr/bin/env bash
set -euo pipefail
PIO_BIN="$$(command -v pio || echo "$$HOME/.local/bin/pio")"
exec "$$PIO_BIN" device monitor -d "$$BUILD_WORKSPACE_DIRECTORY/{pkg}" -e {env} "$$@"
EOF
chmod +x "$@"
""".format(pkg = pkg, env = env),
    )

    sh_binary(
        name = name + "_monitor",
        srcs = [":" + name + "_monitor_script"],
    )
