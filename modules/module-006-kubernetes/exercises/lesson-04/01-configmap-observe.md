# Lesson 4 Step A: ConfigMap

## 환경
- 모든 명령에 --context kind-k8s-lab 명시 (current-context 출력은 기록하지 않음)
- namespace: lesson-04 (create 후 사용)

## 관찰
- apply: configmap/app-config created
- get: DATA 2, AGE 0s
- 서버가 추가한 칸: creationTimestamp(2026-11-28T13:38:42Z), resourceVersion(44826), uid, annotations의 last-applied-configuration
- 값은 문자열로 저장됨 (info, dummy-model-v1)
- describe의 Annotations는 <none> (-o yaml과 다름. describe가 last-applied 주석을 숨기는 것으로 추정, 미검증)

## 가설 (미검증, 다음 단계에서 확인)
- 환경 변수로 주입: 키(LOG_LEVEL, MODEL_NAME)가 변수 이름이 된다.
- 파일로 마운트: 키가 파일 이름, 값이 파일 내용이 된다.
