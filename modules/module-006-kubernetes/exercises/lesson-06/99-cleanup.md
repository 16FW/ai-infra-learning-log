# Lesson 6 정리

## 실행한 명령 (이름 지정 삭제만)
- helm --kube-context kind-k8s-lab -n lesson-06 uninstall hello-dev
- kubectl --context kind-k8s-lab -n lesson-06 get secret (uninstall 뒤 릴리스 Secret이 남는지 확인)
- kubectl --context kind-k8s-lab delete namespace lesson-06
- kubectl --context kind-k8s-lab get namespace

## 결과
- uninstall 뒤 릴리스 Secret(sh.helm.release.v1.hello-dev.v*) 잔존 여부: 미확인 (출력 없음)
- lesson-06 네임스페이스 삭제 여부: 미확인 (출력 없음)

## 가설(미검증)
- uninstall하면 릴리스 이력(Secret)도 함께 지워진다
