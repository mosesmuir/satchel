# Lab 001 glossary

## Agent infrastructure

<a name="noca"></a>

**NOCA** — NVIDIA Open Computer Agent, an experimental toolkit for studying how AI agents use software on an isolated machine. In Lab 001 I used the CLI to provision a Lite sandbox without linking a target.

<a name="operator"></a>

**Operator host** — The machine running NOCA and the gateway. Mine ran RHEL 10.3. The Ubuntu package name describes the sandbox.

<a name="byovm"></a>

**BYOVM · Bring your own VM** — An existing machine that can be registered as a target. A ready sandbox alone tells you nothing about successful target access.

<a name="openshell"></a>

**OpenShell gateway** — The service that coordinates sandbox lifecycle and supervision. A connected gateway can coexist with a failed sandbox.

<a name="supervisor"></a>

**Supervisor** — The OpenShell component monitoring the sandbox boundary. Its health command queries a private Unix socket inside the supervisor container.

<a name="readiness"></a>

**Readiness and health** — NOCA reports the sandbox phase. Podman reports the outcome of a container’s configured probe. On lite-002 those signals disagreed.

<a name="socket"></a>

**Unix domain socket** — A local endpoint for processes to talk through. curl --unix-socket sent HTTP to Podman through a filesystem path. The gateway’s TCP listener was separate.

<a name="compat"></a>

**Docker compatibility** — The podman-docker wrapper translated a CLI invocation into a Podman command. The Docker client instead spoke HTTP to Podman’s compatibility API. The two paths handled the architecture field differently.

<a name="rootless"></a>

**Rootless Podman** — Podman runs under an ordinary host account. Processes use a user namespace to map container identities to host IDs. Access to the user’s API socket still carries that account’s authority.

<a name="oci"></a>

**OCI, crun and conmon** — The Open Container Initiative defines runtime specifications. crun starts processes from those specifications. conmon monitors them. A conmon pidfile warning led me to the earlier crun error.

<a name="tmpfs"></a>

**tmpfs** — A temporary filesystem backed by memory that may also use swap. A program can depend on its ownership and permissions from the moment it starts.

<a name="uid"></a>

**UID, GID and mode** — Numeric user and group ownership plus permission bits. The directory result 10002:10002 700 gave the owner read, write and traversal permissions. Group and other had none.

<a name="selinux"></a>

**SELinux and seccomp** — SELinux applies policy using security labels. Seccomp filters system calls. The host reported both enabled. Establishing the exact restrictions on a given workload takes separate checks.

## Services and memory

<a name="systemd"></a>

**User manager and drop-in** — systemctl --user manages services for an account. A drop-in adds or overrides settings. An empty ExecStart= cleared the old command before the replacement. The lab used temporary files under XDG_RUNTIME_DIR.

<a name="timer"></a>

**systemd timer** — A unit that schedules another unit. An active timer can be waiting while its short-lived service is inactive between probes. Read the latest probe timestamp and exit code.

<a name="oom"></a>

**OOM killer** — When memory runs out, Linux may select a process to terminate. The agent’s recorded OOMKilled value was false. An error mentioning OOM tuning alone does not establish memory exhaustion.

<a name="oom-score"></a>

**oom_score_adj** — A process setting from −1000 through +1000 that affects OOM victim selection. A higher value increases its exposure. This lab’s service inherited 200 and the SSH shell showed 0.

<a name="clamp"></a>

**Clamp** — Keep a value within a bound. Podman’s helper chose the higher of the requested and current adjustments. The exec change reused that helper for rootless processes with an explicit value.

<a name="exec"></a>

**Container exec** — Start another process inside a running container. It gets a process specification of its own. The original process can be healthy even if the runtime cannot launch the probe.

<a name="exit"></a>

**Exit codes** — A command returns a number when it finishes. Zero usually means success. In Bash, echo $? shows the last status. The health check returned 1 and direct podman exec returned 126. The journal explained why.

## Source and evidence

<a name="backport"></a>

**Backport** — Apply a selected upstream change to an older version. My experimental v2 combined two changes on upstream Podman 6.1.4. The packaged RHEL binary remained in place.

<a name="git"></a>

**Git tag, commit and working tree** — A tag names a revision. A commit records a snapshot and its history. The working tree contains local files. The dirty suffix on v2 reflects local source changes beyond the base commit.

<a name="diff"></a>

**Diff and patch** — A diff shows changes. git apply --check tests whether a patch fits the files. Compilation and behavioral tests come next.

<a name="control"></a>

**Control build** — A comparison built from unchanged upstream source. Comparing that build with v1 and v2 helps separate downstream packaging from the edits under test.

<a name="digest"></a>

**Digest and signature** — A digest identifies content. A signature can bind it to a signer under a verification policy. Neither check establishes that an image is free of vulnerabilities.

## Machines and networks

<a name="host"></a>

**Host** — A machine that runs something else. The RHEL virtual machine was a guest of VMware Fusion and the host for Podman containers.

<a name="vm"></a>

**VM · Virtual machine** — A computer simulated in software with its own operating system. The operator VM ran Linux and hosted both lab containers.

<a name="nic"></a>

**NIC · Network interface card** — A computer’s connection to a network. A VM can have a virtual NIC. SSH from another machine uses a network interface. Traffic through a local Unix socket stays inside the host.

<a name="ssh"></a>

**SSH · Secure Shell** — A protocol for opening an encrypted session on another machine. I typed commands on my device and the shell on the RHEL VM ran them.

<a name="cpu"></a>

**CPU and vCPU** — A central processing unit executes instructions. A vCPU is a processor presented to a virtual machine. This VM saw two.

<a name="ram"></a>

**RAM · Random access memory** — Working space for running software and data. Free memory is only part of what Linux can make available to programs.

<a name="gib"></a>

**GiB · Gibibyte** — A unit of 1,073,741,824 bytes. One GB is 1,000,000,000 bytes. The distinction matters when comparing memory figures.

<a name="os"></a>

**OS · Operating system** — Software that manages a machine and provides services to programs. Linux distributions bundle the Linux kernel with tools and other software.

<a name="rhel"></a>

**RHEL · Red Hat Enterprise Linux** — The Linux distribution installed on the operator VM. The Ubuntu name in NOCA’s sandbox package refers to a different layer.

<a name="kernel"></a>

**Kernel** — The part of an operating system that manages memory, processes and access to devices. Containers on this VM share its Linux kernel.

<a name="tcp"></a>

**TCP · Transmission Control Protocol** — Carries an ordered stream of bytes between network endpoints. The gateway’s address includes a TCP port, 8080.

<a name="loopback"></a>

**Loopback and localhost** — A route back to the same network namespace. The gateway client used 127.0.0.1. I checked the listener separately to see which addresses it accepted.

## At the terminal

<a name="shell"></a>

**Shell** — A program that interprets commands. Bash expanded the variable $SUP before it passed the container ID to Podman.

<a name="prompt"></a>

**Prompt** — The text a shell displays when waiting for input. In mmuir@n0c4 the part before @ is the user and the part after it is the machine name. Leave the prompt out when copying a command.

<a name="cli"></a>

**CLI · Command-line interface** — A way to operate software by typing commands. Both docker and podman provide one.

<a name="variable"></a>

**Variable and export** — A name for a value. SUP held a supervisor container ID. Exporting DOCKER_HOST made its value available to programs started by that shell.

<a name="path"></a>

**PATH** — The list of directories a shell searches for commands. Putting the lab directory first made docker select the extracted client.

<a name="flag"></a>

**Flag or option** — A setting passed to a command. The --user option told systemctl to talk to the current user’s service manager.

<a name="pipe"></a>

**Pipe, tee and pipefail** — A pipe sends one command’s output to the next. tee displays it and saves a copy. Bash pipefail lets an earlier failure show up in the pipeline’s exit status.

<a name="process"></a>

**Process** — A running instance of a program. Each scheduled health check starts a new process.

<a name="pid"></a>

**PID · Process ID** — A number identifying a process within a PID namespace. I used the host PID to read the running supervisor’s memory adjustment under /proc.

<a name="journal"></a>

**Journal** — The system log collected by journald. Filtering by the service invocation ID revealed the permission error that the health history left blank.

<a name="system-manager"></a>

**systemd** — Manages services and scheduled work. The system manager handles machine-wide units. A separate user manager ran my Podman API and health checks.

<a name="service"></a>

**Service** — A program or task managed as a unit. A service can run continuously or finish after one check.

<a name="daemon"></a>

**Daemon** — A program that runs in the background. The Docker client here sent requests to the Podman API service.

## Containers and software

<a name="sandbox"></a>

**Sandbox** — An isolated workspace for running software under a policy. In this study NOCA tracked one sandbox while Podman showed two containers for it.

<a name="agent"></a>

**Agent** — Software that acts on a task. The lab provisioned the agent container and checked supervision. It stopped before assigning a task.

<a name="probe"></a>

**Probe** — A small test that asks whether something is working. The supervisor probe contacted a private socket. A failure to launch the probe also counts as a failed check.

<a name="container"></a>

**Container** — One or more processes with an isolated view of resources such as files and process IDs. A container can stop while its image remains on disk.

<a name="image"></a>

**Container image** — A packaged filesystem and settings used to create a container. The same image can start many containers.

<a name="podman"></a>

**Podman** — A tool for creating and managing containers. I used its local commands and its API service.

<a name="docker"></a>

**Docker client** — The docker command sends requests to a container engine. My client connected to Podman through DOCKER_HOST.

<a name="api"></a>

**API · Application programming interface** — An agreed way for software to request work or data from another component. The Docker client asked Podman for the machine architecture.

<a name="endpoint"></a>

**Endpoint** — An address or operation a client can call. The /info endpoint returned details about the engine.

<a name="client"></a>

**Client and server** — A client requests something. A server handles the request. Here both programs ran on the same VM.

<a name="rpm"></a>

**RPM package** — An archive of software and metadata used on RHEL. I verified the package signature and extracted one executable.

<a name="mount"></a>

**Mount** — Makes a filesystem or directory available at a path. In the small ownership test, /test was the mount point.

<a name="parser"></a>

**Parser** — Code that reads structured input and recognizes its parts. Podman rejected uid before it could create the container.

<a name="binary"></a>

**Binary** — Here, an executable built from source code. I kept the original and experimental binaries at separate paths.

<a name="go"></a>

**Go** — The programming language used to write Podman. Its OOMScoreAdj field corresponds to Linux’s oom_score_adj spelling.

<a name="upstream"></a>

**Upstream and downstream** — Upstream is the project developing the software. A distribution packages a downstream version that may include different changes.

<a name="pr"></a>

**PR · Pull request** — A proposed change submitted for review. A merged PR can still be absent from a particular packaged release.
