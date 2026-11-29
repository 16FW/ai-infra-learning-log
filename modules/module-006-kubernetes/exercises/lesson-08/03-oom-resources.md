# Lesson 8 Step C: 메모리 한도와 OOM

## 측정 조건
- 시각: 2026-11-29 16:22~16:29 (KST)
- 컨텍스트: kind-k8s-lab (모든 명령에 --context 명시), 네임스페이스 lesson-08, 노드 k8s-lab-worker
- 이미지: nginx:1.27.4-alpine, requests.memory 16Mi (모든 oom 시도 공통)
- 명령: dd if=/dev/zero of=/dev/shm/fill bs=1M count=100; sleep 3600 (시도 3은 앞에 sleep 10; 추가)

## 예측
- 예측 1: Last State에 Reason OOMKilled, Exit Code 137 (SIGKILL)
- 예측 2: kubectl logs에 OOM 메시지는 남지 않고, 원인은 describe에서 찾는다

## 관찰: oom Pod 세 시도 (사실)
| 시도 | limits.memory | command | STATUS 샘플링(0/20/40/60초) | Last State |
|---|---|---|---|---|
| 1 | 32Mi | dd 즉시 | ContainerCreating -> RunContainerError(2, 6s ago) -> (2, 26s ago) -> (3, 19s ago) | Terminated, Reason StartError, Exit Code 128, Started 1970-01-01, Restart Count 3 |
| 2 | 64Mi | dd 즉시 | ContainerCreating -> RunContainerError(2, 4s ago) -> (2, 24s ago) -> (3, 16s ago) | 시도 1과 동일 |
| 3 | 64Mi | sleep 10; dd | ContainerCreating -> RunContainerError(1, 9s ago) -> (2, 14s ago) -> (3, 6s ago) | 시도 1과 동일 |
- 세 시도의 Message: failed to create containerd task: failed to create shim task: OCI runtime create failed: runc create failed: unable to start container process: container init was OOM-killed (memory limit too low?)
- 컨테이너가 한 번도 시작되지 못함 (Started가 항상 1970-01-01)
- logs oom: 출력 없음 (세 시도 모두). logs oom --previous (시도 1): 출력 없음 (이전에 한 번은 unable to retrieve container logs 메시지, Step A의 crash 사례 참고)
- QoS Class: Burstable (requests 16Mi, limits 다름)
- k8s-lab-worker Allocated resources (시도 1 시점): requests cpu 100m (2%), memory 130Mi (1%), limits memory 32Mi (0%). Step A 시점 memory requests 50Mi에서 증가

## 관찰: 대조 실험 (사실)
- lim64 (limits.memory 64Mi, command sleep 3600): 1/1 Running, RESTARTS 0
- lim256 (limits.memory 256Mi, command sleep 3600): 1/1 Running, RESTARTS 0
- 같은 64Mi 한도에서 sleep은 정상 시작, dd를 쓰는 oom은 StartError

## 예측 vs 실제
- 예측 1: OOMKilled, 137 -> 실제 StartError, Exit Code 128 (불일치). 의도한 OOMKilled/137은 관찰하지 못함
- 예측 2: logs에 OOM 메시지 없음, 원인은 describe에서 확인 -> 일치. 원인 단서(OOM-killed)는 logs가 아니라 describe의 Last State와 Message에 있었음. 다만 앱이 한 줄도 쓰기 전에 죽어서 logs가 비는 것은 자명했음

## 해석과 가설 구분
- 사실: 위 관찰 전부
- 해석: Allocated memory requests 130Mi = 기존 50Mi + oom 16Mi + 남아 있던 pending Pod 64Mi (계산이 맞음)
- 기각된 가설: 32Mi/64Mi가 컨테이너를 시작하기에 모자란다 (lim64가 정상 시작)
- 기각된 가설: dd가 시작 직후 메모리를 채워 StartError로 보고된다 (dd를 10초 늦춰도 동일, Started 1970)
- 미확정: 왜 OOMKilled/137이 아니라 StartError(Exit Code 128)로 보고되는지. 명령(sh -c, dd로 /dev/shm 채우기)과 관련 있어 보이지만 dd가 실제로 실행됐는지도 확인하지 못함
- 미실시 후보: sh -c "sleep 3600"만 있는 Pod로 셸이 원인인지 dd가 원인인지 구분

## 한 줄
- OOM(또는 시작 단계 OOM)의 원인은 컨테이너 로그가 아니라 kubectl describe pod의 Last State(Reason, Exit Code, Message)와 Events에서 확인한다. 같은 메모리 한도 오류가 OOMKilled(137)가 아니라 StartError(128)로 보일 수도 있다
