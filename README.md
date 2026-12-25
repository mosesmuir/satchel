# Moses Muir

Senior Solutions Architect at Red Hat · California

I joined Red Hat in 2013, spending nearly six years handling technical escalations before moving into enterprise architecture in 2019. My background spans Red Hat Enterprise Linux, high-availability clustering, distributed storage with Ceph and Gluster, and systems lifecycle management with Red Hat Satellite.

My early work in edge computing included railroad deployments and support for telecommunications infrastructure, alongside experience with Apache Kafka messaging and distributed systems.

Today I help enterprise customers design, deploy and harden infrastructure, navigate support lifecycles and modernize existing environments. My work spans OpenShift, Kubernetes, OpenShift Virtualization and Ansible Automation Platform, including multi-cluster management with Advanced Cluster Management (ACM) and container security with Advanced Cluster Security (ACS).

My independent research focuses on AI infrastructure, agent isolation, software provenance and the operational security of emerging AI workloads.

## Lab 001 · NVIDIA NOCA on RHEL 10

The supervisor passed its health check over SSH. Under systemd the exact same probe failed. I tested four Podman builds on one VM and traced the difference to the way the runtime handled an OOM adjustment.

```console
mmuir@n0c4:~/noca-lab$ noca sandbox status lite-003 | tee results/lite-003-status.txt
Sandbox:    lite-003
State:      ready
Interface:  lite
Parser:     disabled
```

[Read the study](labs/001/) · [Review the 11 samples](labs/001/health.csv) · [Field notes](https://mosesmuir.com/notes/)

## `$ cat origins.txt`

Online since 1995. I grew up on BBS culture and EFnet, wrote my first C programs around sixth grade, and started running Slackware 7 in 1999.

[mosesmuir.com](https://mosesmuir.com/) · [CV](https://mosesmuir.com/cv.txt) · [LinkedIn](https://www.linkedin.com/in/mosesmuir/)

<!-- EOF -->
