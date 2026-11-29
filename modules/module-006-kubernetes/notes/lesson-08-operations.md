# Lesson 8. 운영과 디버깅 (Operations)

## 핵심 개념
- 진단 순서: `get pod`(STATUS) → `describe pod`(Events, Last State) → `logs`/`logs --previous` → `exec`.
- Events의 `From` 열은 어느 컴포넌트가 남긴 기록인지 알려 준다(`default-scheduler` = 스케줄링 단계, `kubelet` = 이미지 받기·컨테이너 실행 단계).
- `requests`는 스케줄러가 자리를 찾을 때 쓰는 예약량, `limits`는 실행 중 상한이다.

## 동작 원리
- `Pending`: 스케줄러 단계. `FailedScheduling`(Insufficient memory, 컨트롤 플레인 taint) 이벤트만 있고 `Scheduled`/kubelet 이벤트가 없다. 100Gi 요청도 노드 `Allocated resources`에 잡히지 않았다(예약량은 스케줄된 Pod만 합산).
- `ImagePullBackOff`: kubelet이 이미지를 못 받는 단계(`Pulling` → `Failed` → `ErrImagePull` → `ImagePullBackOff`). 컨테이너가 안 떠서 `logs`가 없다.
- `exit 1`로 반복 종료: 컨테이너 실행 후 종료 단계. `Last State`에 `Exit Code 1`, `logs`로 앱 메시지를 본다. 재시작 간격이 처음 60초에 3번, 이후 약 83초에 1번으로 길어졌다.
- 만든 Pod에서 고칠 수 있는 필드는 에러 메시지 목록뿐이다. `command`와 `resources.requests`는 못 고쳐서 지우고 다시 만든다. 이미지는 `apply`로 고쳐지고 같은 Pod가 Running이 됐다.
- `kubectl top nodes`는 `Metrics API not available`로 실패했다.

## 실습에서 한 것
- Pod 3개를 일부러 고장 내고(`imagepull`, `crash`, `pending`) 단계별 증상을 비교.
- 각 Pod를 `apply`로 고쳐 보며 고쳐지는 필드와 안 고쳐지는 필드를 에러 원문으로 확인.
- 메모리 한도 Pod를 만들었지만 `StartError`로 OOM은 재현하지 못했고, 대조군 `sleep` Pod(64Mi, 256Mi)는 정상이었다.

## Infrastructure 연결
ML 서빙의 흔한 장애와 짝이다: 이미지 크기·태그 오류 = `ImagePullBackOff`, 모델 파일 없음 = 반복 종료, 과한 메모리·GPU 요청 = `Pending`, 모델이 한도보다 큰 메모리 = OOMKilled(일반 지식). 이 디버깅 순서가 모니터링(Prometheus, Grafana)과 알림 설계의 출발점이다.

## 면접 포인트
- `requests`는 스케줄러가 노드 선택에 쓰는 예약량이라 실제 메모리를 쓰지 않고, `limits`는 실행 중 상한이며 넘으면 커널(cgroup)이 프로세스를 죽인다.
- `From` 열로 스케줄러 단계와 kubelet 단계를 가르고, kubelet 안에서는 Events 내용과 `Last State`로 이미지 받기와 실행 단계를 가른다.
- prod 장애는 복구가 먼저다: Deployment의 이전 ReplicaSet이나 `helm rollback`으로 되돌린 뒤 `describe` → `logs` → `exec` 순으로 진단한다. 컨테이너가 시작하지 못하면 `logs`가 비므로 `describe`의 `Message` 원문이 핵심 단서다.

## 내 말로 3줄 요약
1. Pod 문제는 `get` → `describe`(Events, Last State) → `logs`/`--previous` → `exec` 순으로 좁히고, Events의 `From` 열로 스케줄러와 kubelet 단계를 가른다.
2. `Pending`은 스케줄러(예약량 부족), `ImagePullBackOff`는 이미지 받기, 반복 종료는 컨테이너 실행 후 실패이며, `requests`는 예약량이고 `limits`는 상한이다.
3. 만든 Pod의 `command`와 `requests`는 못 고쳐서 지우고 다시 만들며, 컨테이너가 시작하지 못하면 `logs`가 비므로 `describe`의 `Message`를 원문으로 읽어야 한다.
