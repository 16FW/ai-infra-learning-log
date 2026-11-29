# Lesson 5 Step A/B: emptyDir

## 측정 조건
- 시각: 2026-11-29 14:07~14:09 (KST)
- 컨텍스트: kind-k8s-lab (모든 명령에 --context 명시)
- 네임스페이스: lesson-05, Pod: empty-pod, 이미지: nginx:1.27.4-alpine, 노드: k8s-lab-worker
- StorageClass (get storageclass):
  - 이름: standard (default)
  - Provisioner: rancher.io/local-path
  - ReclaimPolicy: Delete
  - VolumeBindingMode: WaitForFirstConsumer
  - AllowVolumeExpansion: false

## 관찰 (사실)
- describe Volumes: scratch = EmptyDir (a temporary directory that shares a pod's lifetime), Medium 비어 있음, SizeLimit <unset>
- 파일 쓰기: echo hello > /data/test.txt, cat 결과 hello

## 예측 vs 실제
- (a) 컨테이너만 재시작
  - 예측: 파일 유지
  - 실제: kill 1 후 STATUS Completed -> Running, RESTARTS 1, Pod 이름 동일(empty-pod), cat /data/test.txt = hello (유지)
- (b) Pod 삭제 후 새로 생성
  - 예측: 파일 소멸
  - 실제: ls -la /data 에 . 과 .. 만 있음 (빈 폴더, 소멸)
- 두 예측 모두 일치

## 사실과 가설 구분
- 사실: 위 관찰, 예측 vs 실제, StorageClass 값
- 가설(미검증): emptyDir이 Pod 수명에 묶여 있다는 이유(describe 설명과 일치함), Medium이 비어 있으면 노드 디스크를 쓴다
- 참고: 에코된 명령에 test.txtxt로 보인 건 붙여넣기 글자 겹침으로 추정 (출력은 hello라 test.txt를 읽은 것으로 보임)
