# Lesson 5 Step C: 유지 테스트

## 측정 조건
- 2026-11-29 14:13~14:14 (KST), 컨텍스트 kind-k8s-lab, 네임스페이스 lesson-05
- 이미지 nginx:1.27.4-alpine, 저장소 standard (ReclaimPolicy Delete)
- 삭제는 pvc-pod, data-pvc를 이름으로만 지정, 삭제 후 10초 대기 뒤 확인

## Q2(a) Pod만 삭제 후 같은 PVC로 새 Pod
- 예측: 파일 유지
- 실제: echo persisted > /data/test.txt, pvc-pod 삭제 후 재생성, cat /data/test.txt = persisted (유지)
- 예측 일치. emptyDir(b)에서 빈 폴더였던 것과 대비됨 (저장소가 Pod가 아니라 PVC에 묶여 있음)

## Q2(b) PVC 삭제
- 예측(가설): ReclaimPolicy가 Delete라서 PVC를 지우면 PV와 데이터도 함께 사라진다
- 삭제 전: get pv에 PV Bound(AGE 2m47s), 노드 k8s-lab-worker의 /var/local-path-provisioner 아래에 pvc-bb767ba8-..._lesson-05_data-pvc 폴더 존재, 폴더 안에 test.txt
- 삭제 후: get pv = No resources found, /var/local-path-provisioner 목록 출력 없음(폴더가 사라진 것으로 읽음)
- 실제: 예측 일치

## 사실과 가설 구분
- 사실: 위 관찰 전부 (Q2(a) 유지, PV 소멸)
- 해석: 노드의 데이터 폴더 소멸은 빈 ls 출력에서 읽은 것이며, 해당 경로를 직접 ls해서 확인하진 않았다
- 가설(미검증): PV와 폴더 삭제는 provisioner(local-path-provisioner)가 처리한다. 운영에서 데이터를 남기려면 ReclaimPolicy가 Retain인 PV나 StorageClass가 필요하다
