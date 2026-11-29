# Lesson 8 Step A: 고장 난 Pod 3개 진단

## 측정 조건
- 시각: 2026-11-29 16:09~16:11 (KST)
- kubectl config current-context: kind-k8s-lab (모든 명령에 --context kind-k8s-lab 명시)
- 네임스페이스: lesson-08 (생성). 기존 목록: default, kube-node-lease, kube-public, kube-system, local-path-storage
- 노드: k8s-lab-worker (Pod 배정 노드)
- get pods 시점: apply 후 60초 (sleep 60). 이후 시점의 RESTARTS 변화는 측정하지 않음

## 관찰 (사실)
- top nodes: error: Metrics API not available
- get pods (60초): crash Error RESTARTS 3 (43s ago), imagepull ErrImagePull 0/1, pending Pending 0/1
- imagepull Events: Scheduled(default-scheduler, k8s-lab-worker) -> Pulling(kubelet, x3) -> Failed to pull image "nginx:does-not-exist-999": NotFound ... not found -> ErrImagePull -> Back-off pulling -> ImagePullBackOff
- crash Events: Pulled(already present on machine), Created, Started (x4 over 59s, kubelet), BackOff Back-off restarting failed container
- crash Last State: Terminated, Reason Error, Exit Code 1, Started와 Finished 모두 16:10:32, Restart Count 3
- logs crash: model file not found
- logs crash --previous: unable to retrieve container logs for containerd://02a962... (로그를 못 가져옴)
- pending Events: FailedScheduling (default-scheduler, 61s): 0/2 nodes are available: 1 Insufficient memory, 1 node(s) had untolerated taint(s). preemption: 0/2 nodes are available: 2 Preemption is not helpful for scheduling.
- pending에는 Scheduled 이벤트와 kubelet 이벤트가 없음. QoS Class: pending Burstable, imagepull/crash BestEffort
- k8s-lab-worker Allocated resources: requests cpu 100m (2%), memory 50Mi (0%), limits 0. 100Gi는 포함되지 않음

## 예측 vs 실제
- Q1: top nodes는 Metrics API가 없어 에러 -> 일치
- Q2: 100Gi 요청 Pod는 Pending, 이유는 describe Events의 default-scheduler FailedScheduling(Insufficient memory), kubelet 이벤트 없음, 노드 메모리 미사용 -> 일치 (taint로 컨트롤 플레인 제외도 메시지에 있음)

## 단계 구분 (해석)
- Pending(Scheduled 없음) = 스케줄러 단계, ErrImagePull(Scheduled 있음) = kubelet 이미지 받기 단계, Error/재시작 = 컨테이너 실행 후 종료 단계

## 사실과 가설 구분
- 사실: 위 관찰 전부
- 가설(미검증): metrics-server가 없어서 top이 안 됨(Lesson 1 kube-system 목록에 없었던 것에서 추정). 이전 컨테이너 로그가 이미 정리되어 --previous가 실패했다. 대기 중에는 STATUS가 CrashLoopBackOff로 보일 것이다

## 추가 관찰 (2026-11-29 16:12 KST, apply 후 약 2분 23초)
- get pods: crash Error RESTARTS 4 (98s ago), imagepull ImagePullBackOff 0/1, pending Pending 0/1
- crash 재시작 추이: 60초 시점 RESTARTS 3 (43s ago) -> 2분 23초 시점 RESTARTS 4 (98s ago). 처음 60초에 3번, 이후 약 83초 동안 1번 (재시작 간격이 길어짐)
- crash STATUS는 두 시점 모두 Error (CrashLoopBackOff는 관찰하지 못함)
- imagepull STATUS: ErrImagePull(60초) -> ImagePullBackOff(2분 23초)
- logs crash --previous (두 번째 시도): 아무것도 출력되지 않음 (첫 시도에서는 unable to retrieve container logs for containerd://...)

## 가설 (미검증)
- 재시작 간격이 길어지는 것은 kubelet의 back-off(대기 시간 증가) 때문이다
- 대기 중에 STATUS가 CrashLoopBackOff로 표시될 것이다
- --previous가 실패하거나 비는 것은 이전 컨테이너 로그가 이미 정리되어서일 수 있다
