#!/bin/bash
set -euo pipefail

MODE="server"
INSTALL_DIR="${HOME}/openzero"
ENABLE_KALI="false"
ENABLE_ISO="false"
ENABLE_VOICE="false"
ENABLE_BITNET="false"
ENABLE_BRAVE="auto"
ENABLE_TAB_PILOT="auto"
SKIP_MODEL="false"
INSTALLER_BASE_URL="${OPENZERO_INSTALLER_BASE_URL:-https://github.com/ResearchForumOnline/OpenZero/releases/latest/download}"
INSTALLER_URL="${INSTALLER_BASE_URL}/install.sh"
INSTALLER_CHECKSUM_URL="${INSTALLER_BASE_URL}/install.sh.sha256"

if [[ -f "./ignite.sh" && -f "./openzero_doctor.py" && -d "./brain" ]]; then
    INSTALL_DIR="$(pwd)"
fi

while [[ $# -gt 0 ]]; do
    case "$1" in
        --server) MODE="server" ;;
        --desktop) MODE="desktop" ;;
        --kali) ENABLE_KALI="true" ;;
        --iso) ENABLE_ISO="true" ;;
        --voice) ENABLE_VOICE="true" ;;
        --bitnet) ENABLE_BITNET="true" ;;
        --tab-pilot) ENABLE_TAB_PILOT="true" ;;
        --no-tab-pilot) ENABLE_TAB_PILOT="false" ;;
        --brave) ENABLE_BRAVE="true" ;;
        --no-brave) ENABLE_BRAVE="false" ;;
        --skip-model) SKIP_MODEL="true" ;;
        --dir)
            INSTALL_DIR="$2"
            shift
            ;;
        *)
            echo "Unknown flag: $1"
            exit 1
            ;;
    esac
    shift
done

ENV_FILE="${INSTALL_DIR}/.env"
if [[ -f "${ENV_FILE}" ]] && grep -Eq '^ACTIVE_MODEL=.+$' "${ENV_FILE}"; then
    # Updating the software should not fetch an unrelated default model.
    SKIP_MODEL="true"
fi
if [[ "${ENABLE_BITNET}" != "true" && -f "${ENV_FILE}" ]]; then
    # A previously enabled optional engine may be idle after a model switch.
    if grep -Eq '^(LOCAL_ENGINE=bitnet|ACTIVE_MODEL=bitnet-b1\.58-2b-4t)$' "${ENV_FILE}"; then
        ENABLE_BITNET="true"
    fi
fi

TMP_INSTALL_SCRIPT="$(mktemp)"
TMP_INSTALL_CHECKSUM="$(mktemp)"
trap 'rm -f "${TMP_INSTALL_SCRIPT}" "${TMP_INSTALL_CHECKSUM}"' EXIT

curl -fsSL "${INSTALLER_URL}" -o "${TMP_INSTALL_SCRIPT}"
curl -fsSL "${INSTALLER_CHECKSUM_URL}" -o "${TMP_INSTALL_CHECKSUM}"
EXPECTED_INSTALLER_SHA="$(awk '{print $1}' "${TMP_INSTALL_CHECKSUM}")"
if [[ ! "${EXPECTED_INSTALLER_SHA}" =~ ^[a-fA-F0-9]{64}$ ]]; then
    echo "Invalid installer checksum response."
    exit 1
fi
echo "${EXPECTED_INSTALLER_SHA}  ${TMP_INSTALL_SCRIPT}" | sha256sum -c -
chmod +x "${TMP_INSTALL_SCRIPT}"

ARGS=( "--${MODE}" "--dir" "${INSTALL_DIR}" )
if [[ "${ENABLE_KALI}" == "true" ]]; then
    ARGS+=( "--kali" )
fi
if [[ "${ENABLE_ISO}" == "true" ]]; then
    ARGS+=( "--iso" )
fi
if [[ "${ENABLE_VOICE}" == "true" ]]; then
    ARGS+=( "--voice" )
fi
if [[ "${ENABLE_BITNET}" == "true" ]]; then
    ARGS+=( "--bitnet" )
fi
if [[ "${ENABLE_TAB_PILOT}" == "true" ]]; then
    ARGS+=( "--tab-pilot" )
elif [[ "${ENABLE_TAB_PILOT}" == "false" ]]; then
    ARGS+=( "--no-tab-pilot" )
fi
if [[ "${ENABLE_BRAVE}" == "true" ]]; then
    ARGS+=( "--brave" )
elif [[ "${ENABLE_BRAVE}" == "false" ]]; then
    ARGS+=( "--no-brave" )
fi
if [[ "${SKIP_MODEL}" == "true" ]]; then
    ARGS+=( "--skip-model" )
fi

bash "${TMP_INSTALL_SCRIPT}" "${ARGS[@]}"
