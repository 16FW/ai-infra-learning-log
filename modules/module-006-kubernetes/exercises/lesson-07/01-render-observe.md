# Lesson 7 Step A: 차트 작성과 렌더링

## 측정 조건
- 시각: 2026-11-29 15:35 (KST)
- 릴리스 이름: test (helm template, 클러스터에 설치하지 않음)
- 차트: model-serving 0.1.0, appVersion "1.27.4-alpine"
- kubectl config current-context: 미확인 (이번 출력에 없음). Step A는 lint/template만 사용해 클러스터 영향 없음

## 관찰 (사실)
- helm lint: 1 chart(s) linted, 0 chart(s) failed ([INFO] Chart.yaml: icon is recommended)
- 렌더링된 리소스 이름: Deployment, Service 모두 test-model-serving
- 렌더링된 이미지: "nginx:1.27.4-alpine" (values의 image.tag가 ""라서 default가 appVersion을 채움)
- 레이블: app.kubernetes.io/name: model-serving, app.kubernetes.io/instance: test가 Deployment metadata.labels, spec.selector.matchLabels, Pod template labels, Service selector 4곳에서 동일
- replicas: 기본 1, --set replicaCount=3이면 replicas: 3 (렌더링 출력 24번째 줄)
- resources: values.yaml은 memory가 먼저인데 렌더링은 cpu, memory 순으로 출력됨
- 렌더링 출력 순서: Service가 Deployment보다 먼저

## 예측 vs 실제 (Q2 앞부분)
- 예측: --set이 값을 덮어쓴다
- 실제: replicaCount 기본값 1이 --set 3으로 바뀜 (일치). -f 파일과의 우선순위 비교는 Step B에서 확인 예정

## 사실과 가설 구분
- 사실: 위 관찰 전부
- 가설(미검증): toYaml이 키를 알파벳 순으로 정렬한다. 출력 순서는 Helm이 리소스 종류에 정한 순서를 따른다
