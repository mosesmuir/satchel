# Moses Muir

Senior Solutions Architect at Red Hat · California

I spent nearly six years working on Ceph and Gluster escalations before moving into enterprise architecture. These days I help enterprise teams decide what to modernize, what to automate, and what’s worth leaving alone.

I work with OpenShift and Kubernetes, automate across Linux and Windows with Ansible, and advise teams on software provenance and AI workload isolation.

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
