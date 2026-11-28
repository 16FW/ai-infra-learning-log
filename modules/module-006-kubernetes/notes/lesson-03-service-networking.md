# Lesson 3. Service와 클러스터 네트워킹

## 핵심 개념
- Pod IP는 Pod가 교체될 때마다 바뀐다(실습에서 10.244.1.16 → .18). 호출하는 쪽이 따라갈 수 없다.
- Service: 라벨 selector로 Pod 묶음을 찾아 그 앞에 고정 주소와 DNS 이름을 두고 요청을 나눠 주는 객체.
- ClusterIP: Service의 기본 type. 클러스터 안에서만 쓰는 가상 IP(실습 값 10.96.44.141, Pod 대역 10.244.1.x와 다름).
- 클러스터 DNS: Service는 <이름>.<네임스페이스>.svc.cluster.local로 풀린다. 이름을 풀어 주는 CoreDNS도 kube-dns Service(10.96.0.10) 뒤에 있다.
- 밖에서 접근하는 type(NodePort, LoadBalancer)과 Ingress는 이후에 다룬다.

## 동작 원리
- Pod의 /etc/resolv.conf: nameserver는 kube-dns의 ClusterIP, search는 <자기 네임스페이스>.svc.cluster.local → svc.cluster.local → cluster.local, ndots:5.
- http://web 호출 → search로 web.lesson-03.svc.cluster.local → CoreDNS가 ClusterIP 반환 → 노드의 kube-proxy 규칙이 EndpointSlice의 Pod 주소 중 하나로 변환 → Pod.
- 다른 네임스페이스에서 web은 search가 그 네임스페이스에서 시작해 풀리지 않아 bad address(이름 해석 실패)이고, web.lesson-03은 svc.cluster.local이 붙어 풀린다.
- Pod 주소 목록(EndpointSlice)은 Pod 교체에 따라 갱신된다. 삭제 직후 주소가 즉시 빠졌고 약 3초 뒤 새 Pod 주소가 추가됐다.

## 실습에서 한 것
- 네임스페이스 lesson-03에 Deployment(복제본 3, nginx:1.27.4-alpine)와 ClusterIP Service 작성.
- Service 뒤 주소 3개가 Pod IP 3개와 일치함을 describe와 EndpointSlice로 확인.
- web Pod 안에서 짧은 이름과 FQDN으로 호출, 다른 네임스페이스 Pod(client)에서 web은 bad address, web.lesson-03은 성공.
- 12회 호출 분산: Pod별 4/3/5. 엄격한 라운드로빈은 아님(표본이 작아 방식은 미확정).
- Pod 하나 삭제: Pod IP는 바뀌고(.16 → .18) CLUSTER-IP(10.96.44.141)는 그대로.

## Infrastructure 연결
- 모델 서빙 Pod 여러 개를 하나의 안정된 주소 뒤에 두고, 호출하는 서비스는 Pod IP를 몰라도 된다. 롤링 업데이트로 Pod가 바뀌어도 주소는 그대로다.
- Docker의 사용자 정의 네트워크 DNS가 Service DNS로, -p 포트 공개가 NodePort/Ingress로 이어진다.

## 면접 포인트
- Service가 필요한 이유: Pod IP는 교체될 때마다 바뀌어 호출하는 쪽이 따라갈 수 없다. Service는 라벨 selector로 Pod를 찾아 바뀌지 않는 가상 IP(ClusterIP)와 DNS 이름을 주고 요청을 나눠 준다.
- http://web이 Pod에 도달하는 경로: search로 FQDN 확장 → CoreDNS가 ClusterIP 반환 → kube-proxy 규칙이 EndpointSlice의 Pod 주소 중 하나로 변환.
- 다른 네임스페이스에서 이름이 안 풀리는 이유: Pod의 search 목록은 자기 네임스페이스에서 시작하므로 짧은 이름 web은 자기 네임스페이스에서만 확장된다. <이름>.<네임스페이스>로 호출해야 한다.
- 롤링 업데이트에 readiness probe가 필요한 이유: probe가 없으면 시작만 된 Pod가 Ready로 취급돼 모델 로딩 중에도 요청을 받는다. 모델 로딩 완료 시에만 성공을 주는 probe를 두면 준비된 Pod만 주소 목록에 들어간다. 위험은 부정확한 probe, 의존성까지 보는 깊은 probe의 연쇄 이탈, 느린 롤아웃이다.

## 내 말로 3줄 요약
1. Pod IP는 교체될 때마다 바뀌므로, Service가 라벨로 Pod를 찾아 바뀌지 않는 ClusterIP와 DNS 이름을 주고 요청을 나눠 준다.
2. 이름은 search 경로로 FQDN이 되어 CoreDNS가 ClusterIP로 풀고, kube-proxy 규칙이 EndpointSlice의 Pod 중 하나로 보낸다.
3. 같은 네임스페이스에서는 짧은 이름, 다른 네임스페이스에서는 <이름>.<네임스페이스>로 호출하며, Pod가 바뀌어도 Service IP는 그대로다.
