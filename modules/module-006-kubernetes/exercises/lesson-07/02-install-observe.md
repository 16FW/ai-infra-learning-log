# Lesson 7 Step B: 설치와 값 병합

## 측정 조건
- 시각: 2026-11-29 15:39 (KST), 컨텍스트 kind-k8s-lab (helm --kube-context, kubectl --context 명시), 네임스페이스 lesson-07
- 차트 model-serving 0.1.0, 릴리스 dev, prod
- kubectl config current-context, 기존 네임스페이스 목록: 미확인 (출력 없음)

## 관찰 (사실)
- 설치 시간 (time, 1회): dev(--wait 없음) real 1.019s, prod(--wait --timeout 90s) real 2.679s
- 설치 결과: 둘 다 STATUS deployed, REVISION 1, TEST SUITE None
- get deploy: dev-model-serving 1/1, prod-model-serving 3/3 (get 시점)
- Pod: dev 1개, prod 3개 모두 1/1 Running
- Pod 레이블: app.kubernetes.io/instance=<릴리스>, app.kubernetes.io/name=model-serving, pod-template-hash
- Deployment, Service 레이블에 app.kubernetes.io/managed-by=Helm이 있음 (템플릿에는 쓰지 않았고 Pod에는 없음)
- helm install --help의 --wait 설명: Pod, PVC, Service, Deployment 등의 최소 개수가 ready가 될 때까지 기다린 뒤 릴리스를 성공으로 표시
- get values prod: replicaCount: 3, resources.requests.memory: 64Mi (-f의 replicaCount: 2는 표시되지 않음)
- get manifest prod의 resources: requests cpu: 50m, memory: 64Mi (cpu는 prod 값 파일에 없고 차트 기본값)
- get endpointslices: dev-model-serving-w928p 주소 1개(10.244.1.29), prod-model-serving-p7c8l 주소 3개(10.244.1.30, .31, .32)

## 예측 vs 실제 (Q2)
- 예측: --set이 -f 파일보다 우선해 3
- 실제: prod 3/3, get values도 3 (일치)

## 해석과 가설 구분
- 사실: 위 관찰 전부
- 해석: 중첩 맵(resources.requests)도 키 단위로 병합됨 (cpu 기본값 유지, memory만 덮어씀). instance 레이블이 Service가 고르는 Pod를 가름 (Endpoints 1개 대 3개)
- 해석: dev가 get 시점에 이미 1/1이었던 것은 prod 설치를 기다린 뒤 get을 했기 때문. 이번에는 deployed와 Ready의 차이를 직접 관찰하지 못함
- 가설(미검증): prod가 1.7초 더 걸린 이유는 --wait로 3개 Pod의 Ready를 기다렸기 때문 (1회 측정). Helm이 managed-by 레이블을 설치 시 넣는다. 이미지는 노드에 이미 있어 새로 받지 않았다
