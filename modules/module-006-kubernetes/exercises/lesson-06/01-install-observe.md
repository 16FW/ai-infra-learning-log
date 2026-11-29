# Lesson 6 Step A/B: 차트와 설치

## 차트 구조 (helm create hello)
- 파일: Chart.yaml, .helmignore, values.yaml, templates/(deployment, service, serviceaccount, ingress, httproute, hpa, _helpers.tpl, NOTES.txt, tests/test-connection.yaml)
- Chart.yaml: name hello, type application, version 0.1.0 (차트 버전), appVersion "1.16.0" (앱 버전)
- values.yaml: replicaCount 1, image.repository nginx, image.tag "" (주석: 비우면 appVersion 사용), pullPolicy IfNotPresent, service ClusterIP 80
- helm lint: 1 chart(s) linted, 0 failed ([INFO] icon is recommended)
- helm template의 image: nginx:1.16.0 (deployment), busybox (tests/test-connection.yaml의 테스트 Pod)

## 값 파일
- values-dev.yaml: replicaCount 1, image.tag "1.27.4-alpine"
- values-prod.yaml: replicaCount 2, image.tag "1.27.4-alpine"

## 설치 (helm install hello-dev ./hello -f values-dev.yaml, 14:45:06 KST)
- 결과: STATUS deployed, REVISION 1, helm list에 hello-0.1.0 / APP VERSION 1.16.0
- 만들어진 리소스(get all): Service hello-dev (ClusterIP 10.96.253.188, 80/TCP), Deployment hello-dev, ReplicaSet hello-dev-8f7d994c5, Pod hello-dev-8f7d994c5-ps6nr
- 이름 규칙: 릴리스 이름 hello-dev가 차트 이름 hello를 포함해 리소스 이름이 hello-dev (hello-dev-hello 아님)
- 설치 직후 Pod 0/1 ContainerCreating, Deployment 0/1인데 Helm은 STATUS deployed (준비 완료와 별개)

## 사실과 가설 구분
- 사실: 위 관찰 전부
- 가설(미검증): deployed가 Ready와 다른 이유는 --wait를 쓰지 않았기 때문이다. tests/ 아래 busybox Pod는 helm test 때만 쓰인다
- 미확인: Pod 이미지가 1.27.4-alpine인지, Pulling 없이 떴는지 (describe pod를 하지 않음)

## 추가 확인 (2026-11-29 14:47 KST)
- Pod 이미지: nginx:1.27.4-alpine (values-dev.yaml의 image.tag가 적용됨)
- 이벤트: Container image "nginx:1.27.4-alpine" already present on machine and can be accessed by the pod (새로 받지 않음)
- 위 "미확인: Pod 이미지/Pulling 여부"는 이 관찰로 확정. 처음 가설(노드에 이미 있음)이 맞음
