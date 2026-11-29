# Lesson 5. 볼륨과 PV/PVC

## 핵심 개념
- 컨테이너 안의 데이터는 컨테이너와 함께 사라진다(Module 005와 같은 문제).
- emptyDir: Pod가 생길 때 만들어지는 빈 폴더. 컨테이너가 재시작해도 남고 Pod가 지워지면 사라진다.
- PV(PersistentVolume): 실제 저장소 한 덩어리. PVC(PersistentVolumeClaim): "이만큼 주세요"라는 요청서. Pod는 PV가 아니라 PVC를 가리킨다.
- StorageClass와 동적 프로비저닝: PVC를 만들면 PV를 자동으로 만드는 규칙. 이 클러스터는 standard(default), provisioner rancher.io/local-path.

## 동작 원리
- standard는 VolumeBindingMode가 WaitForFirstConsumer라 PVC만 만들면 Pending이고 PV가 없다. Pod가 배치되면 그 노드에 PV(HostPath, /var/local-path-provisioner/...)가 생기고 PVC가 Bound가 된다.
- 자동 생성된 PV에는 Node Affinity(kubernetes.io/hostname)가 붙어 특정 노드에 묶인다.
- ReclaimPolicy가 Delete라 PVC를 지우면 PV도 사라지고 노드의 데이터 폴더도 사라진 것으로 보인다.

## 실습에서 한 것
- emptyDir: 컨테이너만 재시작(kill 1, RESTARTS 1)하면 파일 유지, Pod를 지우고 새로 만들면 빈 폴더.
- PVC(100Mi, ReadWriteOnce): Pod 삭제 후 같은 PVC로 새 Pod를 만들면 파일 유지. PVC를 지우면 PV 소멸.
- 관찰한 사실: PVC 단독은 Pending이고 PV 없음, PV는 Pod가 배치된 뒤 생성, AllowVolumeExpansion은 false.
- 가설(미검증): 노드 폴더 삭제는 provisioner가 처리, Node Affinity 때문에 이 PV를 쓰는 Pod는 다른 노드로 못 옮긴다, 클러스터를 지우면 노드 안의 데이터도 사라진다.

## Infrastructure 연결
- 학습 체크포인트처럼 Pod보다 오래 살아야 하는 데이터는 PVC에 둔다.
- 서빙용 모델 가중치는 이미지에 굽거나 볼륨에서 읽을 수 있고, 갱신 빈도와 이미지 크기로 고른다.
- Docker 볼륨과 바인드 마운트가 PV/PVC와 hostPath로 이어진다.

## 면접 포인트
- emptyDir과 PVC의 차이: emptyDir은 Pod 수명에 묶여 Pod가 지워지면 사라지고, PVC는 Pod와 독립이라 새 Pod가 같은 PVC로 데이터를 이어서 쓴다.
- PV와 PVC를 나누는 이유: Pod는 저장소의 실제 구현(노드 폴더, 클라우드 디스크)을 몰라도 요청서(PVC)만 가리키면 되고, 저장소 공급은 StorageClass와 운영자가 맡는다.
- WaitForFirstConsumer를 쓰는 이유: Pod가 놓일 노드를 먼저 정해야 PV를 같은 노드에 만들 수 있기 때문이다.
- ReclaimPolicy: Delete는 PVC를 지우면 PV와 데이터도 함께 지우고, Retain은 남긴다. 중요한 데이터는 Retain이나 백업이 필요하다.
- 체크포인트와 가중치 저장: 체크포인트는 Pod보다 오래 살아야 하므로 PVC(위험은 노드 고정, Delete 정책, 백업), 가중치는 이미지로 버전 고정과 롤백이 쉽지만 큰 이미지를 노드마다 받는 병목과 재빌드가 위험이다.

## 내 말로 3줄 요약
1. emptyDir은 Pod가 지워지면 사라지고, PVC는 Pod와 독립이라 새 Pod가 같은 데이터를 이어서 쓴다.
2. PVC만 만들면 Pending이고 Pod가 배치된 뒤 그 노드에 PV가 자동으로 생겨 Bound가 된다(WaitForFirstConsumer).
3. 이 클러스터는 ReclaimPolicy가 Delete라 PVC를 지우면 PV와 데이터도 사라지고, local-path PV는 특정 노드에 묶인다.
