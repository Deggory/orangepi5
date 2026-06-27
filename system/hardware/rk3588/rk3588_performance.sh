#!/usr/bin/env bash
set -euo pipefail

# Orange Pi 5 / RK3588 performance setup helper.
#
# Runtime role:
# - Discover CPU cpufreq, devfreq, thermal and fan sysfs nodes dynamically.
# - Optionally apply conservative performance locks for sunnypilot bring-up.
# - Print a report that can be saved before/after camera/model latency tests.
#
# Hardware assumptions:
# - RK3588/RK3588S class board such as Orange Pi 5.
# - CPU cores 0-3 are A55 little cores; 4-7 are A76 big cores.
# - NPU/DMC/GPU devfreq node names vary by kernel, so paths are discovered.

usage() {
  cat <<'EOF'
Usage:
  rk3588_performance.sh --report
  rk3588_performance.sh --apply --report

Options:
  --apply     Write governors/frequency limits. Requires root.
  --report    Print discovered CPU/devfreq/thermal/fan state.
  --help      Show this help.

Environment overrides:
  RK3588_CPU_GOVERNOR=performance
  RK3588_CPU_LITTLE_TARGET=1800000
  RK3588_CPU_BIG_TARGET=2208000
  RK3588_NPU_TARGET=1000000000
  RK3588_DMC_TARGET=2112000000
  RK3588_GPU_TARGET=1000000000
  RK3588_DEVFREQ_GOVERNOR=performance

Notes:
  Targets are clamped to available_frequencies when the kernel exposes them.
  Missing or read-only nodes are reported and skipped rather than hard-failing.
EOF
}

APPLY=0
REPORT=0
for arg in "$@"; do
  case "$arg" in
    --apply) APPLY=1 ;;
    --report) REPORT=1 ;;
    --help|-h) usage; exit 0 ;;
    *) echo "unknown argument: $arg" >&2; usage >&2; exit 2 ;;
  esac
done

if [[ "$APPLY" -eq 0 && "$REPORT" -eq 0 ]]; then
  REPORT=1
fi

CPU_GOVERNOR="${RK3588_CPU_GOVERNOR:-performance}"
CPU_LITTLE_TARGET="${RK3588_CPU_LITTLE_TARGET:-1800000}"
CPU_BIG_TARGET="${RK3588_CPU_BIG_TARGET:-2208000}"
NPU_TARGET="${RK3588_NPU_TARGET:-1000000000}"
DMC_TARGET="${RK3588_DMC_TARGET:-2112000000}"
GPU_TARGET="${RK3588_GPU_TARGET:-1000000000}"
DEVFREQ_GOVERNOR="${RK3588_DEVFREQ_GOVERNOR:-performance}"

log() {
  printf '%s\n' "$*"
}

warn() {
  printf 'WARN: %s\n' "$*" >&2
}

have_word() {
  local word="$1"
  local file="$2"
  [[ -r "$file" ]] && tr ' ' '\n' < "$file" | grep -qx "$word"
}

write_sysfs() {
  local value="$1"
  local path="$2"
  if [[ "$APPLY" -eq 0 ]]; then
    log "DRY: $path <= $value"
    return 0
  fi
  if [[ "$(id -u)" -ne 0 ]]; then
    warn "need root to write $path"
    return 1
  fi
  if [[ ! -e "$path" ]]; then
    warn "missing $path"
    return 1
  fi
  if [[ ! -w "$path" ]]; then
    warn "not writable $path"
    return 1
  fi
  printf '%s' "$value" > "$path" || {
    warn "failed writing $value to $path"
    return 1
  }
}

write_freq_limits() {
  local dir="$1"
  local selected="$2"
  local min_path="$dir/min_freq"
  local max_path="$dir/max_freq"
  if [[ ! -e "$min_path" && ! -e "$max_path" ]]; then
    min_path="$dir/scaling_min_freq"
    max_path="$dir/scaling_max_freq"
  fi

  local cur_min cur_max
  cur_min="$(cat "$min_path" 2>/dev/null || true)"
  cur_max="$(cat "$max_path" 2>/dev/null || true)"

  if [[ "$cur_min" =~ ^[0-9]+$ && "$cur_max" =~ ^[0-9]+$ ]]; then
    if (( selected > cur_max )); then
      [[ -e "$max_path" ]] && write_sysfs "$selected" "$max_path" || true
      [[ -e "$min_path" ]] && write_sysfs "$selected" "$min_path" || true
    elif (( selected < cur_min )); then
      [[ -e "$min_path" ]] && write_sysfs "$selected" "$min_path" || true
      [[ -e "$max_path" ]] && write_sysfs "$selected" "$max_path" || true
    else
      [[ -e "$max_path" ]] && write_sysfs "$selected" "$max_path" || true
      [[ -e "$min_path" ]] && write_sysfs "$selected" "$min_path" || true
    fi
  else
    [[ -e "$max_path" ]] && write_sysfs "$selected" "$max_path" || true
    [[ -e "$min_path" ]] && write_sysfs "$selected" "$min_path" || true
  fi
}

nearest_available_freq() {
  local target="$1"
  local available_file="$2"
  if [[ ! -r "$available_file" ]]; then
    printf '%s\n' "$target"
    return
  fi

  local best=""
  local max_seen=""
  local freq
  for freq in $(tr ' ' '\n' < "$available_file" | grep -E '^[0-9]+$' | sort -n); do
    max_seen="$freq"
    if (( freq <= target )); then
      best="$freq"
    fi
  done

  if [[ -n "$best" ]]; then
    printf '%s\n' "$best"
  elif [[ -n "$max_seen" ]]; then
    printf '%s\n' "$max_seen"
  else
    printf '%s\n' "$target"
  fi
}

cpu_target_for_core() {
  local cpu="$1"
  local idx="${cpu##*cpu}"
  if [[ "$idx" =~ ^[0-9]+$ ]] && (( idx >= 4 )); then
    printf '%s\n' "$CPU_BIG_TARGET"
  else
    printf '%s\n' "$CPU_LITTLE_TARGET"
  fi
}

apply_cpu_policy() {
  local cpu policy governor_file available_governors available_freq target selected
  for cpu in /sys/devices/system/cpu/cpu[0-9]*; do
    policy="$cpu/cpufreq"
    [[ -d "$policy" ]] || continue
    governor_file="$policy/scaling_governor"
    available_governors="$policy/scaling_available_governors"
    available_freq="$policy/scaling_available_frequencies"

    if [[ -e "$governor_file" ]]; then
      if have_word "$CPU_GOVERNOR" "$available_governors"; then
        write_sysfs "$CPU_GOVERNOR" "$governor_file" || true
      else
        warn "$cpu does not advertise CPU governor $CPU_GOVERNOR"
      fi
    fi

    target="$(cpu_target_for_core "$cpu")"
    selected="$(nearest_available_freq "$target" "$available_freq")"
    write_freq_limits "$policy" "$selected"
    if [[ -e "$policy/scaling_setspeed" && "$CPU_GOVERNOR" == "userspace" ]]; then
      write_sysfs "$selected" "$policy/scaling_setspeed" || true
    fi
  done
}

classify_devfreq() {
  local node="$1"
  local text
  text="$(basename "$node") $(readlink -f "$node" 2>/dev/null || true)"
  text="${text,,}"
  if [[ "$text" == *npu* || "$text" == *rknpu* ]]; then
    printf 'npu\n'
  elif [[ "$text" == *dmc* || "$text" == *ddr* || "$text" == *memory* ]]; then
    printf 'dmc\n'
  elif [[ "$text" == *gpu* || "$text" == *mali* ]]; then
    printf 'gpu\n'
  else
    printf 'other\n'
  fi
}

target_for_devfreq_class() {
  case "$1" in
    npu) printf '%s\n' "$NPU_TARGET" ;;
    dmc) printf '%s\n' "$DMC_TARGET" ;;
    gpu) printf '%s\n' "$GPU_TARGET" ;;
    *) printf '\n' ;;
  esac
}

apply_devfreq_policy() {
  local node klass target selected
  for node in /sys/class/devfreq/*; do
    [[ -d "$node" ]] || continue
    klass="$(classify_devfreq "$node")"
    target="$(target_for_devfreq_class "$klass")"
    [[ -n "$target" ]] || continue

    selected="$(nearest_available_freq "$target" "$node/available_frequencies")"
    if [[ -e "$node/governor" ]]; then
      if have_word "$DEVFREQ_GOVERNOR" "$node/available_governors"; then
        write_sysfs "$DEVFREQ_GOVERNOR" "$node/governor" || true
      elif have_word userspace "$node/available_governors"; then
        write_sysfs userspace "$node/governor" || true
      else
        warn "$node does not advertise devfreq governor $DEVFREQ_GOVERNOR or userspace"
      fi
    fi

    write_freq_limits "$node" "$selected"
    [[ -e "$node/userspace/set_freq" ]] && write_sysfs "$selected" "$node/userspace/set_freq" || true
  done
}

report_cpu() {
  log "== CPU cpufreq =="
  local cpu policy idx governor cur min max
  for cpu in /sys/devices/system/cpu/cpu[0-9]*; do
    policy="$cpu/cpufreq"
    [[ -d "$policy" ]] || continue
    idx="${cpu##*cpu}"
    governor="$(cat "$policy/scaling_governor" 2>/dev/null || true)"
    cur="$(cat "$policy/scaling_cur_freq" 2>/dev/null || true)"
    min="$(cat "$policy/scaling_min_freq" 2>/dev/null || true)"
    max="$(cat "$policy/scaling_max_freq" 2>/dev/null || true)"
    log "cpu$idx governor=${governor:-?} cur=${cur:-?} min=${min:-?} max=${max:-?}"
  done
}

report_devfreq() {
  log "== devfreq =="
  local node klass governor cur min max
  for node in /sys/class/devfreq/*; do
    [[ -d "$node" ]] || continue
    klass="$(classify_devfreq "$node")"
    governor="$(cat "$node/governor" 2>/dev/null || true)"
    cur="$(cat "$node/cur_freq" 2>/dev/null || true)"
    min="$(cat "$node/min_freq" 2>/dev/null || true)"
    max="$(cat "$node/max_freq" 2>/dev/null || true)"
    log "$(basename "$node") class=$klass governor=${governor:-?} cur=${cur:-?} min=${min:-?} max=${max:-?}"
  done
  if [[ -r /sys/kernel/debug/rknpu/load ]]; then
    log "rknpu_load=$(tr '\n' ' ' < /sys/kernel/debug/rknpu/load)"
  fi
}

report_thermal() {
  log "== thermal =="
  local zone name temp
  for zone in /sys/class/thermal/thermal_zone*; do
    [[ -d "$zone" ]] || continue
    name="$(cat "$zone/type" 2>/dev/null || true)"
    temp="$(cat "$zone/temp" 2>/dev/null || true)"
    log "$(basename "$zone") type=${name:-?} temp_millic=${temp:-?}"
  done
}

report_fan() {
  log "== hwmon fan/pwm =="
  local hw name pwm
  for hw in /sys/class/hwmon/hwmon*; do
    [[ -d "$hw" ]] || continue
    name="$(cat "$hw/name" 2>/dev/null || true)"
    for pwm in "$hw"/pwm*; do
      [[ -e "$pwm" ]] || continue
      log "$(basename "$hw") name=${name:-?} $(basename "$pwm")=$(cat "$pwm" 2>/dev/null || true)"
    done
  done
}

if [[ "$APPLY" -eq 1 ]]; then
  log "Applying RK3588 performance policy..."
  apply_cpu_policy
  apply_devfreq_policy
fi

if [[ "$REPORT" -eq 1 ]]; then
  report_cpu
  report_devfreq
  report_thermal
  report_fan
fi
