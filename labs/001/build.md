# Test record and replication notes

The CSV is a manual transcription of selected fields from the terminal on 25 December 2026, PST (UTC−08). Each row records the last probe visible at inspection time. The shell printed its clock just before reading Podman. Subsecond timestamps may therefore extend beyond the printed second. Run `python3 check.py` here with Python 3.11+ to check sample count, advancing timestamps and results. This checks the saved evidence only.

```console
mmuir@n0c4:~/noca-lab$ rpm -q crun podman systemd
crun-1.31-1.el10_3.x86_64
podman-6.1.4-5.el10_3.x86_64
systemd-257-33.el10_3.4.x86_64
```

## Baselines

| Component | Version or revision |
|---|---|
| RHEL package | podman-6.1.4-5.el10_3.x86_64 |
| Upstream v6.1.4 | 464c15fec06f0074c916f9eff87c4806869c2833 |
| [tmpfs change](https://github.com/podman-container-tools/podman/pull/29987) | 1c975cf8f85dbbc947d6278f195a0bfaa527e109 |
| [exec change](https://github.com/podman-container-tools/podman/pull/30243) | 5816cc40c678dc1d2c00ba022c3614c3eb99e365 |
| Local v2 SHA-256 | 531326af1bd88f216754d3133a3a2a791b9c361afda77410182fb16a0c00d970 |
| Supervisor image digest | sha256:aa681d8264af6ee860e38349ed3c76609a51778eb6d0f02743df03787b80a290 |

The local binary hash identifies this build. Build timestamps can change it. I made no changes to the packaged executable. My locally compiled builds came from upstream source, so they can differ from the vendor build in other ways.

## Build sequence

I used a disposable RHEL VM. Build dependencies included Git, Go, GCC, make, libseccomp-devel, systemd-devel, glib2-devel and gpgme-devel from CodeReady Builder. I set GOMAXPROCS=1 and GOFLAGS=-p=1 to limit parallelism. I used `make -j1 bin/podman` at each step, preserving the mode and SELinux context of each binary under a separate filename.

1. **Control** · Start at upstream v6.1.4 with a clean tree. Confirm the commit and build it.
2. **v1** · Compare pkg/util/mount_opts.go with the file at the tmpfs revision above. I copied that file after reviewing the diff. Only this file changed, with 17 insertions and one deletion. Build again.
3. **v2** · Review PR 30243 on top of v1 and run git apply --check before applying. The new files touched are libpod/oci_conmon_exec_common.go and test/system/030-run.bats. The combined diff covers three files with 34 insertions and two deletions. I applied the test change. My reported measurements come from the live supervisor experiment. I did not run the BATS suite.
4. **Compare** · Use a disposable running supervisor. Replace SUP with its active ID. Run each build under the same user manager. The manual checks update health history, so use a different fresh sandbox for passive observation.

```bash
for binary in /usr/bin/podman "$HOME/noca-lab/bin/"podman-{control,patched,patched-v2}; do
  systemd-run --user --wait --collect "$binary" healthcheck run "${SUP:?set supervisor ID}"
  printf '%s exit=%s\n' "$binary" "$?"
done
```

## Observe the fresh sandbox

The user service overrides selected the v1 and then v2 executables with an empty ExecStart= followed by the new ExecStart. The API socket stayed at $XDG_RUNTIME_DIR/podman/podman.sock. The Docker CLI and Cosign were on the lab PATH. I used the pinned base image from the study and left signature checks enabled. Identify the new supervisor via podman ps and set SUP again. Verify the timer references v2.

```bash
systemctl --user list-units --all --full --no-pager | grep -F "${SUP:?set fresh supervisor ID}"
for i in {1..11}; do
  date -Is
  podman inspect "$SUP" --format '{{json .State.Health}}' | jq -c '{Status,FailingStreak,last:.Log[-1]}'
  if [ "$i" -lt 11 ]; then sleep 30; fi
done
```

## Rollback plan

Untested. Save work and retire disposable sandboxes before changing the API service. On the lab VM, remove only the two lab drop-ins (90-noca-lab.conf and 91-noca-lab-v2.conf) from $XDG_RUNTIME_DIR/systemd/user/podman.service.d. Reload the user manager, restart its Podman API service, then inspect ExecStart and DropInPaths. Confirm /usr/bin/podman is active and recheck any generated timers. Restore the VM snapshot if required. Reboot persistence and recovery remain open tests.
