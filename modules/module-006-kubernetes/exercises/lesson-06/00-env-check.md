# Lesson 6 환경 확인

## 사실
- helm: v3.22.1 (GitCommit d6c1a0e..., go1.26.9)
- 컨텍스트 옵션: --kube-context (환경 변수 $HELM_KUBECONTEXT도 있음). 모든 helm 명령에 --kube-context kind-k8s-lab 명시, kubectl에는 --context kind-k8s-lab 명시
- 네임스페이스 lesson-06 생성 (namespace/lesson-06 created)

## 미확인
- 다른 네임스페이스 상태(get namespace 출력 없음)

## 추가 확인 (2026-11-29 14:47 KST)
- get namespace: default, kube-node-lease, kube-public, kube-system, lesson-06, local-path-storage (lesson-03~05는 목록에 없음)
- 위 "미확인: 다른 네임스페이스 상태" 항목은 이 출력으로 채움
