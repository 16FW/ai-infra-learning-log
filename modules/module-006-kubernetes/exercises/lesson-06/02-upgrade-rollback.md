# Lesson 6 Step B: 업그레이드와 롤백

## 측정 조건
- 2026-11-29 14:45 KST, 컨텍스트 kind-k8s-lab, 네임스페이스 lesson-06, 릴리스 hello-dev
- 순서: install(14:45:06) -> upgrade -f values-prod.yaml(14:45:20) -> rollback 1(14:45:21)

## history 변화
- upgrade 뒤: 1 superseded (Install complete), 2 deployed (Upgrade complete)
- rollback 뒤: 1 superseded, 2 superseded, 3 deployed (Rollback to 1)
- get deployment (롤백 뒤): hello-dev 1/1, UP-TO-DATE 1, AVAILABLE 1

## 예측 vs 실제 (Q2)
- 예측: 롤백해도 번호는 1로 돌아가지 않고 새 리비전 3 (Rollback to 1)
- 실제: 일치

## 사실과 가설 구분
- 사실: 위 관찰 전부 (리비전 번호, STATUS, DESCRIPTION)
- 해석: 롤백 뒤 1/1은 리비전 1의 값(replicaCount 1)과 일치
- 미확인: 리비전 2에서 복제본이 2개였는지 (upgrade와 rollback이 1초 간격이라 2 상태를 관찰하지 못함)

## 추가 확인 (2026-11-29 14:47 KST)
- helm get values hello-dev --revision 2: USER-SUPPLIED VALUES = image.tag 1.27.4-alpine, replicaCount 2
- 사실: 리비전 2에 replicaCount 2가 기록되어 있음
- 미확인 유지: 리비전 2 시점에 Pod가 실제로 2개였는지 (1초 만에 롤백해 관찰하지 못함)
- 해석: 리비전별 값이 릴리스 Secret에 저장되어 조회됨
