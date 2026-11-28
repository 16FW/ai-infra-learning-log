## 측정 조건
2026-11-28 20:5x / 복제본 3 / 이미지 nginx:1.27.4-alpine / 네임스페이스 lesson-03 / kind-k8s-lab, other-project 중지

## 관찰
Pod 3개 (모두 k8s-lab-worker, Running 1/1)
  web-59d784f4ff-7j6h4 10.244.1.16 / -lqmzt 10.244.1.14 / -slfbs 10.244.1.15
Service web: TYPE ClusterIP, CLUSTER-IP 10.96.44.141, PORT 80/TCP, TargetPort 80/TCP
  Selector app=web, Session Affinity None, Events 없음
  Endpoints: 10.244.1.15:80, 10.244.1.16:80, 10.244.1.14:80
EndpointSlice web-pnpdk: ADDRESSTYPE IPv4, PORTS 80, ENDPOINTS 10.244.1.15, .16, .14

## 예측 vs 실제
Q1(주소 개수): 예측 3개 / 실제 3개 (Pod IP 3개와 모두 일치)
ClusterIP 대역: 예측 Pod IP와 다름 / 실제 10.96.x.x(서비스 대역) vs 10.244.1.x(Pod 대역)
type 미지정 시 기본값: 예측 ClusterIP / 실제 ClusterIP

## 사실과 가설
사실: describe의 Endpoints와 EndpointSlice가 같은 주소를 보여 줌
가설(미검증): ClusterIP는 어느 노드에도 붙어 있지 않은 가상 IP, kube-proxy가 전달 규칙을 설치함
