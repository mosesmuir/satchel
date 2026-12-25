# NVIDIA NOCA on RHEL 10 with rootless Podman

**LAB 001** · Experimental study · 25 Dec 2026 · ~8 min read

<details>
<summary>Table of contents</summary>

- [01 / Where Docker fits](#s01)
- [02 / Reduce the failure to one mount](#s02)
- [03 / Ready, yet unhealthy](#s03)
- [04 / Follow the code](#s04)
- [05 / Let the timer do the work](#s05)
- [06 / What I would carry forward](#s06)
- [07 / Test record](#test-record)
- [08 / Study glossary](glossary.md)

</details>

[Study glossary](glossary.md) · [Sample data](health.csv) · [Check the data](check.py) · [Build notes](build.md)

NVIDIA Open Computer Agent ([NOCA](glossary.md#noca)) is an experimental toolkit for studying how AI agents use browsers, desktop apps and terminals on an isolated machine. NVIDIA released [v0.0.1](https://github.com/NVIDIA/NOCA/releases/tag/v0.0.1) on December 16, 2026, nine days before this write-up.

If I ask an [agent](glossary.md#agent) to read one log file, what stops it from reading my private keys? NVIDIA publishes its NOCA code under the open source license [Apache 2.0](https://github.com/NVIDIA/NOCA). That gives me a way to trace how the software handles permissions and lets other engineers inspect the same code and repeat my tests.

I started with the [operator host](glossary.md#operator). Could I run a supervised [sandbox](glossary.md#sandbox) on [RHEL](glossary.md#rhel) 10 with [rootless](glossary.md#rootless) [Podman](glossary.md#podman) and [SELinux](glossary.md#selinux) enforcing? Next I’ll link a disposable virtual machine and test whether the agent can read a sample log while a mock private key stays off limits.

[OpenShell](glossary.md#openshell) said my sandbox was [ready](glossary.md#readiness). Podman had counted 1,663 consecutive failures on its [supervisor](glossary.md#supervisor). I ran the same [probe](glossary.md#probe) from my [SSH](glossary.md#ssh) session. It passed.

The question that got me unstuck was simple. **Who starts the health check?**

I used a two-[vCPU](glossary.md#cpu) RHEL [VM](glossary.md#vm) with 1.6 [GiB](glossary.md#gib) of usable [RAM](glossary.md#ram). I installed the [Docker client](glossary.md#docker) locally for NOCA. Two changes from [upstream](glossary.md#upstream) Podman got a fresh Lite sandbox through provisioning and five minutes of sampled health checks.

> **Scope** · I tested the operator host through sandbox readiness. I haven’t linked a target VM, run an agent task, or tested recovery after reboot. These are personal lab results from experimental builds. They establish no vendor support or certification.

<a name="s01"></a>

## 01 / Where Docker fits

The first error said the [daemon](glossary.md#daemon) was unreachable. Yet the rootless [Podman socket](glossary.md#socket) answered `/_ping` and its Docker-compatible `/info` [endpoint](glossary.md#endpoint) returned `amd64`. I read the script at `/usr/bin/docker`. It handed every argument to Podman.

NOCA asked for `docker info --format '{{.Architecture}}'`. The Podman [CLI](glossary.md#cli) expected `{{.Host.Arch}}`. Even pointing the wrapper at a nonexistent Docker socket left `docker ps` working. That made it a poor test of [API](glossary.md#api) connectivity.

```console
mmuir@n0c4:~$ podman info --format '{{.Host.Arch}}'
amd64
```

I verified the Docker CLI [RPM](glossary.md#rpm) signature against the imported Docker release key, extracted just the client and put it first in my [shell](glossary.md#shell)’s [PATH](glossary.md#path). The client negotiated API 1.44 with Podman. The gateway started as a [user service](glossary.md#service). At that point my [container](glossary.md#container) list was still empty.


```mermaid
flowchart TD
    N0["NOCA CLI"]
    N1["Docker CLI"]
    N2["OpenShell gateway"]
    N3["Podman API socket"]
    N4["Agent"]
    N5["Supervisor"]
    N0 --> N1
    N0 --> N2
    N1 --> N3
    N2 --> N3
    N3 --> N4
    N3 --> N5
```

Two callers reach the same rootless Podman API. The gateway runs on the host.

<a name="s02"></a>

## 02 / Reduce the failure to one mount

The first sandbox failed during container creation. I took NOCA out of the test and changed one [tmpfs](glossary.md#tmpfs) option at a time on the packaged Podman build.

| Options on /test | Create |
|:---|:---|
| rw | Passed through Docker API |
| rw,mode=1777 | Passed locally |
| rw,uid=10002 | Rejected locally and via API |
| rw,uid=0 or uid=1000 | Both rejected locally |
| rw,gid=10002 | Rejected locally |

```console
mmuir@n0c4:~/noca-lab$ podman create --name noca-test-c --tmpfs /test:rw,uid=10002 ghcr.io/nvidia/noca:latest /bin/true
Error: unknown mount option "uid=10002": invalid mount option
```

Even [UID](glossary.md#uid) 0 failed. That led me to the [option parser](glossary.md#parser). The copies of `pkg/util/mount_opts.go` I checked in upstream v6.1.4 and v6.2.1 were byte-identical. [Podman PR #29987](https://github.com/podman-container-tools/podman/pull/29987) added handling for uid and gid on tmpfs.

I built an unmodified upstream [control](glossary.md#control), reproduced the rejection, then brought the parser change into my v1 build. Accepting the option only answered half the question. I wanted to see the owner and permissions **inside** a running container.

```bash
"$HOME/noca-lab/bin/podman-patched" run --rm --network=none --tmpfs /test:rw,uid=10002,gid=10002,mode=0700 --entrypoint /usr/bin/stat ghcr.io/nvidia/noca:latest -c '%u:%g %a %n' /test
```

```
10002:10002 700 /test
```

I saw the same result through the Docker client against the patched socket. The test used the local tag at the time. For a repeat run, use the verified [digest](glossary.md#digest) recorded below. The real supervisor used a different identity, 65534, with a private /run [mount](glossary.md#mount) for its sockets.

<a name="s03"></a>

## 03 / Ready, yet unhealthy

With the first change, lite-002 came up. Its supervisor reported a connected session. The scheduled health check kept returning 1. A successful manual run could reset the streak, so I watched the timestamps advance without intervening.

I ran the supervisor probe directly, first in my shell and then under the [systemd](glossary.md#system-manager) user manager. [SUP](glossary.md#variable) holds the running supervisor’s container ID. The second command gave me a service invocation ID to look up in the [journal](glossary.md#journal).

```bash
podman exec "$SUP" /openshell-supervisor health --socket /run/openshell/health.sock
systemd-run --user --wait --collect /usr/bin/podman exec "$SUP" /openshell-supervisor health --socket /run/openshell/health.sock
```

The first returned 0. The second returned 126. The journal explained why the second result was so useful.

```
crun: write to `/proc/self/oom_score_adj`: Permission denied
```


```mermaid
flowchart TD
    N0["Supervisor probe"]
    N1["SSH shell"]
    N2["User service"]
    N3["Exit 0"]
    N4["Exit 126"]
    N5["OOM write denied"]
    N0 --> N1
    N0 --> N2
    N1 --> N3
    N2 --> N4
    N4 --> N5
```

The same direct probe on lite-002 took two paths. The service failed during [process](glossary.md#process) setup.

The [kernel](glossary.md#kernel) uses this adjustment when choosing a process to kill under memory pressure. Here, [crun](glossary.md#oci) failed while trying to **set** the adjustment during [exec](glossary.md#exec). Adding RAM would leave that permission check in place.

| Where I read the adjustment | Value |
|:---|---:|
| SSH shell | 0 |
| User manager configuration | 100 |
| Transient user service | 200 |
| Live supervisor process | 200 |

```console
mmuir@n0c4:~/noca-lab$ cat /proc/$$/oom_score_adj
0
```

```console
mmuir@n0c4:~/noca-lab$ systemctl show "user@$(id -u).service" -p OOMScoreAdjust
OOMScoreAdjust=100
```

I never captured the exact value crun tried to write. The running supervisor’s 200 describes its existing process. Podman prepares another process specification for exec.

<a name="s04"></a>

## 04 / Follow the code

I searched for the kernel spelling and the [Go](glossary.md#go) spelling in one pass. The optional separator in `[_-]?` matches an underscore, a hyphen or neither.

```bash
git --no-pager grep -inE 'oom[_-]?score' -- libpod
git --no-pager grep -n 'maybeClampOOMScoreAdj' -- libpod
git --no-pager grep -n 'os.Executable' -- libpod/healthcheck_linux.go
```

In v6.1.4 I found a call to the [clamp](glossary.md#clamp) helper during startup. In `prepareProcessExec`, Podman copied the stored process specification without that check. [crun issue #2466](https://github.com/containers/crun/issues/2466) described the same split between shell and service. [Podman PR #30243](https://github.com/podman-container-tools/podman/pull/30243) applied the existing helper during rootless exec when an adjustment was specified.

I applied that change on top of v1 and built v2. I kept the same running supervisor for all four checks. Each command ran in a fresh systemd user service without the [timer](glossary.md#timer)’s `--ignore-result` [flag](glossary.md#flag).

| Podman binary | Manual health check under systemd |
|:---|---:|
| RHEL 6.1.4-5 | 1 |
| Upstream 6.1.4 control | 1 |
| v1 · tmpfs change | 1 |
| v2 · both changes | **0** |

The v1 versus v2 comparison is the strongest result. Only v2 passed in that four-way run. Its direct supervisor probe also returned 0 and its tmpfs test still returned `10002:10002 700 /test`.

<a name="s05"></a>

## 05 / Let the timer do the work

Podman’s timer creation code obtains its own executable path. The timer on lite-002 referenced v1. I changed the user API service to v2 using a temporary systemd [drop-in](glossary.md#systemd) and provisioned lite-003 with the same base [image](glossary.md#image) digest.

**The first running sandbox stopped during the change.** Within two seconds of the API restart, OpenShell logged a connection read error while waiting for the supervisor. It moved lite-002 from Ready to Error and stopped the sandbox. The agent exited 0 with [OOMKilled](glossary.md#oom) false. The timing implicates the restart. I haven’t isolated the cause or reproduced the sequence. I would drain active work before repeating the change.

For lite-003 I checked the generated timer’s command line. It named v2. I sampled the latest result every 30 seconds and left the probe alone.

> **11 of 11 samples healthy** · 00:18:31 to 00:23:32 PST on December 25. Every sample showed a fresh timestamp, [exit 0](glossary.md#exit) and a failure streak of 0. The samples cannot rule out failures between reads.

```console
mmuir@n0c4:~/noca-lab$ noca sandbox status lite-003 | tee results/lite-003-status.txt
Sandbox:    lite-003
State:      ready
Interface:  lite
Parser:     disabled
```

The earlier timer also used `--ignore-result`. A successful systemd unit status alone could have hidden a failed probe. I used the container’s health history as the acceptance test.

<a name="s06"></a>

## 06 / What I would carry forward

If I had stopped at the gateway, I would have missed the mount problem. If I had stopped at sandbox readiness, I would have missed the failed probes. My acceptance test now includes a scheduled check under the identity and manager that will actually run it.

Before relying on this setup I’d repeat the checks on current vendor packages, test a linked VM and exercise restart recovery on a disposable sandbox. The temporary overrides live under the user runtime directory. I kept the packaged executable intact.

```console
mmuir@n0c4:~/noca-lab$ getenforce
Enforcing
```

<a name="test-record"></a>

## 07 / Test record

- VMware Fusion, RHEL 10.3 x86_64, two vCPUs, 1.6 GiB usable RAM, systemd 257, crun 1.31 and conmon 2.2.1.
- NOCA 0.0.1, OpenShell 0.1.4, Lite mode, noca-ubuntu-24.04 sandbox package. RHEL was the operator [OS](glossary.md#os).
- Docker CLI 29.10.2, rootless Podman 6.1.4, Go 1.27.5. SELinux was enforcing. Podman reported seccomp enabled on the host.
- NOCA reported successful agent image signature verification. Its log said transparency-log verification was disabled for private signatures.
- Base image used for lite-003 and resolved by lite-001 and lite-002
  `ghcr.io/nvidia/noca@sha256:b72c5ddfa7b297011f1c03fcdd43031c3ace462cb6cf85ee9b65a001ecd6596f`

I ran these tests on my own VM with AI assistance for troubleshooting, source review and editing. The upstream contributors wrote both fixes. My work here was to isolate the failures, adapt those changes and measure the result.

[Kernel OOM scoring](https://docs.kernel.org/filesystems/proc.html) · [Podman health checks](https://docs.podman.io/en/latest/markdown/podman-healthcheck-run.1.html) · [NOCA overview](https://docs.nvidia.com/noca/docs/overview)
