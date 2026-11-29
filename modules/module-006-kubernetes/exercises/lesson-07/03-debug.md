# Lesson 7 Step C: 일부러 오류 만들기

## 측정 조건
- 시각: 2026-11-29 15:42 (KST), 컨텍스트 kind-k8s-lab (--context 명시), 네임스페이스 lesson-07
- 원본 차트는 건드리지 않고 /tmp/model-serving-bug 복사본만 수정
- 릴리스 이름 t, dry-run=server 사용 (실제 생성 없음)

## C-1. 오타 (.Values.replicaCount -> .Values.replicaCnt)
- helm lint: 통과 (1 chart(s) linted, 0 chart(s) failed)
- helm lint --strict: 통과 (--strict는 "fail on lint warnings", 이 오타는 경고로 안 잡힘)
- helm template: replicas: 뒤가 빈칸 (에러 없음)
- 서버 dry-run: last-applied에 "replicas":null, 실제 스펙에는 replicas: 1이 채워짐
- dry-run 뒤 get deploy: dev-model-serving, prod-model-serving만 존재 (t-model-serving 없음)
- 예측 vs 실제 (Q1): 예측 "에러 없이 빈 값, lint는 못 잡을 수 있다" = 실제 일치

## C-2. 셀렉터와 Pod 레이블 불일치 (Pod 레이블을 app: wrong으로)
- 에러 원문: The Deployment "t-model-serving" is invalid: spec.template.metadata.labels: Invalid value: {"app":"wrong"}: `selector` does not match template `labels`
- 가리키는 필드: spec.template.metadata.labels
- 같이 렌더링된 Service는 service/t-model-serving created (server dry run)으로 통과
- 워밍업 예측(셀렉터와 레이블이 다르면 Deployment가 거부된다) = 실제 일치

## 사실과 가설 구분
- 사실: 위 관찰 전부
- 해석: 거부는 helm이 아니라 쿠버네티스 서버가 함. 오타는 렌더링, lint, dry-run을 모두 통과하고 서버 기본값(1)이 적용됨
- 가설(미검증): 복제본 3인 환경에서 오타가 나면 조용히 1개로 배포될 수 있다. helm은 쿠버네티스 규칙을 알지 못해 lint가 selector 불일치를 못 잡는다

## 차트 설계에서 막는 방법 (한 줄, 이번에 적용해 보지 않음)
- 오타: 필수 값에 required 함수나 values.schema.json을 써서 렌더링 단계에서 실패하게 한다. 레이블: 셀렉터와 Pod 레이블을 같은 include 조각에서 가져온다 (오늘 차트의 방식)
