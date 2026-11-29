# Lesson 5 Step C: PVC / PV

## 측정 조건
- 컨텍스트: kind-k8s-lab, 네임스페이스: lesson-05, PVC: data-pvc (100Mi, ReadWriteOnce, storageClassName 미지정)
- 관찰은 두 번에 걸쳐 함: (1) PVC와 Pod를 연결해 Bound까지 본 첫 번째 PVC, (2) 이후 PVC만 단독으로 다시 만들어 본 PVC (별개의 객체)

## 관찰 (사실)
### PVC만 단독 적용 (2026-11-29 14:15 KST, 두 번째 PVC)
- get pvc: STATUS Pending, VOLUME/CAPACITY 비어 있음, STORAGECLASS standard (기본 클래스가 자동 적용됨), AGE 0s
- get pv: No resources found (PV 미생성)
- describe pvc: Used By <none>, Events = WaitForFirstConsumer (waiting for first consumer to be created before binding)
- 예측(Pending) = 실제(Pending) 일치

### Pod를 연결한 뒤 (첫 번째 PVC)
- pvc-pod: Running, NODE k8s-lab-worker, IP 10.244.1.24
- PVC data-pvc: Bound, 100Mi, RWO, STORAGECLASS standard (AGE 14s)
- PV 자동 생성: pvc-bb767ba8-ce68-4164-b8cc-9adfd4485821 (AGE 2s), Claim lesson-05/data-pvc
  - ReclaimPolicy: Delete
  - Provisioner: rancher.io/local-path (provisioned-by 주석), selected-node 주석 k8s-lab-worker
  - Source: HostPath, /var/local-path-provisioner/pvc-bb767ba8-ce68-4164-b8cc-9adfd4485821_lesson-05_data-pvc (HostPathType DirectoryOrCreate)
  - Node Affinity: kubernetes.io/hostname in [k8s-lab-worker]
  - VolumeMode Filesystem, Finalizers [kubernetes.io/pv-protection]
- PV가 PVC보다 나중에 생성됨 (PV AGE가 PVC보다 짧음): PVC만 있을 때 PV가 없었던 관찰과 일치

## 사실과 가설 구분
- 사실: 위 관찰 전부, PVC 단독 상태 Pending과 WaitForFirstConsumer 이벤트, 자동 생성된 PV의 ReclaimPolicy Delete와 Node Affinity
- 해석(관찰에서 읽은 것): PV는 PVC가 아니라 PVC를 쓰는 Pod가 생길 때 만들어진다. 데이터는 k8s-lab-worker 노드(Docker 컨테이너) 파일시스템 안에 있다
- 가설(미검증): 클러스터를 지우면 노드 안의 데이터도 함께 사라진다. PV Node Affinity 때문에 이 PV를 쓰는 Pod는 다른 노드로 옮겨 갈 수 없다(재생성된 Pod의 노드는 이번에 확인하지 않음)
