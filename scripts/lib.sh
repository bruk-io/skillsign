# shellcheck shell=bash
# Helpers for this repository's shell scripts: ./entrypoint and everything in
# scripts/. A script sources this file near its top. Sourcing it defines functions
# and changes nothing else.
#
# Adapted from source.sh in Samuel Leslie's bash-script-template,
# https://github.com/ralish/bash-script-template, under the MIT License. Its
# notice is at the end of this file and goes wherever the file goes.
#
# What changed from the original, and why:
# - It runs on bash 3.2, the bash a stock Mac has.
# - Messages go to stderr and only results go to stdout, so a script's output can
#   be piped.
# - Colour needs stderr to be a terminal, NO_COLOR to be unset and TERM not to be
#   dumb, as well as no --no-colour flag.
# - The error handler says which command failed, on which line, with which code.
# - Temporary files use plain mktemp, because mktemp --tmpdir is GNU only.
# - Usage mistakes exit with 64, as the entrypoint contract says.
# - The sudo helpers (check_superuser, run_as_root) and build_path are left out:
#   a build or setup script should never need root, and nothing here edits PATH.
#
# Exit codes: 0 success, 1 something outside the script failed, 2 the script
# itself is wrong, 64 the script was called wrongly.

# DESC: Records where the script is and how it was called. Call it first.
# ARGS: $@: the script's arguments
# OUTS: orig_cwd, script_path, script_dir, script_name, script_params, ta_none
# shellcheck disable=SC2034
function script_init() {
    readonly orig_cwd="$PWD"
    readonly script_params="$*"
    readonly script_path="${BASH_SOURCE[1]}"
    script_dir="$(cd "$(dirname "$script_path")" > /dev/null 2>&1 && pwd -P)"
    script_name="$(basename "$script_path")"
    readonly script_dir script_name
    # Empty until colour_init turns colour on. The exit handler uses it.
    ta_none=''
}

# DESC: Handles an unexpected error. Set it as the ERR trap:
#         trap 'script_trap_err "$?" "$LINENO" "$BASH_COMMAND"' ERR
# ARGS: $1 (optional): exit code, 1 by default
#       $2 (optional): line of the command that failed
#       $3 (optional): the command that failed
function script_trap_err() {
    local exit_code=1

    # No recursion, and nothing else is fatal while this runs.
    trap - ERR
    set +o errexit
    set +o pipefail

    if [[ ${1-} =~ ^[0-9]+$ ]]; then
        exit_code="$1"
    fi

    if [[ -n ${2-} ]]; then
        printf '%s: line %s: %s exited with %s\n' \
            "${script_name-$0}" "$2" "${3-a command}" "$exit_code" >&2
    fi

    # In cron mode the output was held back. Show it now, since this run failed.
    if [[ -n ${cron-} ]]; then
        if [[ -n ${script_output-} ]]; then
            exec 1>&3 2>&4
        fi
        printf '***** Abnormal termination of script *****\n' >&2
        printf 'Script path:       %s\n' "${script_path-$0}" >&2
        printf 'Script parameters: %s\n' "${script_params-}" >&2
        printf 'Exit code:         %s\n' "$exit_code" >&2
        if [[ -n ${script_output-} ]]; then
            # shellcheck disable=SC2312
            printf 'Output:\n\n%s\n' "$(cat "$script_output")" >&2
        else
            printf 'Output:            none, it failed before cron_init\n' >&2
        fi
    fi

    exit "$exit_code"
}

# DESC: Cleans up on every exit. Set it as the EXIT trap:
#         trap script_trap_exit EXIT
#       A script with its own cleanup calls this at the end of it.
function script_trap_exit() {
    cd "${orig_cwd-$PWD}" || true

    if [[ -n ${cron-} && -f ${script_output-} ]]; then
        rm -f "$script_output"
    fi

    if [[ -d ${script_lock-} ]]; then
        rmdir "$script_lock"
    fi

    if [[ -n ${ta_none-} ]]; then
        printf '%s' "$ta_none" >&2
    fi
}

# DESC: Exits with a message. Code 0 prints it to stdout, anything else to stderr
#       through the error handler.
# ARGS: $1 (required): the message
#       $2 (optional): exit code, 0 by default
function script_exit() {
    if [[ $# -eq 1 ]]; then
        printf '%s\n' "$1"
        exit 0
    fi

    if [[ ${2-} =~ ^[0-9]+$ ]]; then
        if [[ $2 -eq 0 ]]; then
            printf '%s\n' "$1"
            exit 0
        fi
        printf '%s%s%s\n' "${fg_red-}" "$1" "${ta_none-}" >&2
        script_trap_err "$2"
    fi

    script_exit 'Missing required argument to script_exit()!' 2
}

# DESC: Sets the colour variables, or leaves them empty when colour is off.
# OUTS: ta_bold, ta_none, fg_red, fg_green, fg_yellow, fg_blue
# shellcheck disable=SC2034
function colour_init() {
    if [[ -z ${no_colour-} && -z ${NO_COLOR-} && -t 2 && ${TERM-dumb} != dumb ]]; then
        ta_none="$(tput sgr0 2> /dev/null || true)"
        ta_bold="$(tput bold 2> /dev/null || true)"
        fg_red="$(tput setaf 1 2> /dev/null || true)"
        fg_green="$(tput setaf 2 2> /dev/null || true)"
        fg_yellow="$(tput setaf 3 2> /dev/null || true)"
        fg_blue="$(tput setaf 4 2> /dev/null || true)"
    else
        ta_none='' ta_bold='' fg_red='' fg_green='' fg_yellow='' fg_blue=''
    fi
    readonly ta_none ta_bold fg_red fg_green fg_yellow fg_blue
}

# DESC: Sets tmp_root to the folder for temporary files: $TMPDIR without its
#       trailing slash, or /tmp. A Mac sets TMPDIR with a trailing slash, and bash
#       cannot strip a suffix and fall back in one expansion, so it takes two steps.
#       It sets a variable rather than printing, so no command substitution hides
#       a failure from set -e.
# OUTS: tmp_root
function tmp_root() {
    tmp_root="${TMPDIR:-/tmp}"
    tmp_root="${tmp_root%/}"
}

# DESC: In cron mode, holds all output in a temporary file. The error handler
#       shows it if the run fails, and the exit handler deletes it otherwise.
# OUTS: script_output
function cron_init() {
    if [[ -n ${cron-} ]]; then
        tmp_root
        script_output="$(mktemp "$tmp_root/${script_name}.XXXXXX")"
        readonly script_output
        exec 3>&1 4>&2 1> "$script_output" 2>&1
    fi
}

# DESC: Makes sure only one copy of the script runs. mkdir either creates the
#       directory or fails, in one step, so two copies can't both get the lock.
#       The exit handler releases it.
# ARGS: $1 (required): system, for one copy on the machine, or user, for one
#       copy per user
# OUTS: script_lock
function lock_init() {
    local lock_dir
    if [[ ${1-} == 'system' ]]; then
        lock_dir="/tmp/$script_name.lock"
    elif [[ ${1-} == 'user' ]]; then
        tmp_root
        lock_dir="$tmp_root/$script_name.$UID.lock"
    else
        script_exit 'Missing or invalid argument to lock_init()!' 2
    fi

    if mkdir "$lock_dir" 2> /dev/null; then
        readonly script_lock="$lock_dir"
        verbose_print "Acquired script lock: $script_lock"
    else
        script_exit "Another copy is running, or a stale lock is left over: $lock_dir" 1
    fi
}

# DESC: Prints a message to stderr, in green unless another colour is given.
# ARGS: $1 (required): the message
#       $2 (optional): a colour variable such as "$fg_yellow"
#       $3 (optional): any value leaves off the newline
function pretty_print() {
    if [[ $# -lt 1 ]]; then
        script_exit 'Missing required argument to pretty_print()!' 2
    fi

    local colour="${2-${fg_green-}}"
    if [[ -n ${3-} ]]; then
        printf '%s%s%s' "$colour" "$1" "${ta_none-}" >&2
    else
        printf '%s%s%s\n' "$colour" "$1" "${ta_none-}" >&2
    fi
}

# DESC: pretty_print, only with --verbose.
function verbose_print() {
    if [[ -n ${verbose-} ]]; then
        pretty_print "$@"
    fi
}

# DESC: Checks that a program is on PATH.
# ARGS: $1 (required): the program
#       $2 (optional): how to install it. Given, a missing program ends the script
#       with that advice. Left out, the function returns 1 and the script decides.
function check_binary() {
    if [[ $# -lt 1 ]]; then
        script_exit 'Missing required argument to check_binary()!' 2
    fi

    if command -v "$1" > /dev/null 2>&1; then
        verbose_print "Found dependency: $1"
        return 0
    fi

    if [[ -n ${2-} ]]; then
        script_exit "$1 is not installed. $2" 1
    fi
    verbose_print "Missing dependency: $1" "${fg_red-}"
    return 1
}

# DESC: Runs one step for ./entrypoint doctor and setup. Set step_mode to check
#       or fix, and step_problems to 0, before the first step. doctor only
#       reports; setup also runs the fix when the check fails. A step whose
#       prerequisites fail is skipped, so one missing tool doesn't cascade into a
#       page of failures. step_problems ends up 1 when anything is left to do.
# ARGS: $1 (required): what is checked, as a short phrase
#       $2 (required): a function that succeeds when all is well. It prints and
#                      asks nothing.
#       $3 (required): a function that fixes it, or '' when no script can
#       $4 (required): what to do by hand when there is no fix or the fix fails,
#                      or ''
#       $5... (optional): checks that must pass before this one means anything
function step() {
    if [[ $# -lt 4 ]]; then
        script_exit 'Missing required argument to step()!' 2
    fi

    local what="$1" check="$2" fix="$3" manual="$4" need
    shift 4
    for need in "$@"; do
        if ! "$need" > /dev/null 2>&1; then
            pretty_print "skip  $what, until the step it needs passes" "${fg_yellow-}"
            step_problems=1
            return 0
        fi
    done

    if "$check" > /dev/null 2>&1; then
        pretty_print "ok    $what"
        return 0
    fi

    if [[ ${step_mode-check} == fix && -n $fix ]]; then
        pretty_print "fix   $what" "${fg_yellow-}"
        "$fix" || true
        if "$check" > /dev/null 2>&1; then
            pretty_print "ok    $what"
            return 0
        fi
    fi

    pretty_print "FAIL  $what" "${fg_red-}"
    if [[ ${step_mode-check} == check && -n $fix ]]; then
        pretty_print '      Run: ./entrypoint setup' "${fg_red-}"
    elif [[ -n $manual ]]; then
        pretty_print "      $manual" "${fg_red-}"
    fi
    step_problems=1
}

# DESC: Like step, for something worth having that nothing depends on, such as an
#       editor or an assistant. It prints a warning with the advice when the check
#       fails, never counts as a problem, and has no fix, so setup leaves it alone.
# ARGS: $1 (required): what is recommended, as a short phrase
#       $2 (required): a function that succeeds when it is in place
#       $3 (required): the advice, such as where to get it
#       $4... (optional): checks that must pass before this one means anything
function recommend() {
    if [[ $# -lt 3 ]]; then
        script_exit 'Missing required argument to recommend()!' 2
    fi

    local what="$1" check="$2" advice="$3" need
    shift 3
    for need in "$@"; do
        if ! "$need" > /dev/null 2>&1; then
            return 0
        fi
    done

    if "$check" > /dev/null 2>&1; then
        pretty_print "ok    $what"
        return 0
    fi
    pretty_print "warn  $what" "${fg_yellow-}"
    pretty_print "      $advice" "${fg_yellow-}"
}

# ---- Licence of the original bash-script-template ----
#
# The MIT License (MIT)
#
# Copyright (c) Samuel Leslie
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.
