## 측정 조건
2026-11-28 21:2x / kind-k8s-lab / 네임스페이스 lesson-03, lesson-03-other / nginx:1.27.4-alpine

## DNS
같은 네임스페이스: http://web 과 http://web.lesson-03.svc.cluster.local 모두 HTML 응답
resolv.conf: search lesson-03.svc.cluster.local svc.cluster.local cluster.local / nameserver 10.96.0.10 / ndots:5
kube-system Service kube-dns CLUSTER-IP 10.96.0.10 (nameserver와 동일)
다른 네임스페이스(lesson-03-other, client Pod): http://web -> wget: bad address 'web' (exit 1)
                                              http://web.lesson-03 -> 성공
(첫 exec 실패 "container not found"는 client가 ContainerCreating이었기 때문)

## 분산 (12회 호출, 전후 차이)
7j6h4 4 / lqmzt 3 / slfbs 5 (합 12)

## 예측 vs 실제
Q2 후반: 예측 다른 네임스페이스에서 web은 실패(DNS 오류) / 실제 bad address (일치)
C-1: 예측 정확한 4/4/4가 아님 / 실제 4/3/5 (일치)

## 사실과 가설
사실: nameserver == kube-dns CLUSTER-IP, bad address 오류, 12회 합계 일치
가설(미검증): kube-proxy가 확률적으로 Pod를 고름(방식 미확인), client의 search 경로 구조
