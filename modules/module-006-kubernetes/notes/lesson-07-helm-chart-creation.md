# Lesson 7. Helm 차트 직접 만들기

## 핵심 개념
- 차트는 values(입력)를 템플릿에 넣어 YAML을 만드는 함수다. `.Values`는 values.yaml과 `-f`, `--set`을 합친 값(`--set`이 우선), `.Release`는 Helm이 채우는 릴리스 정보(이름 등), `.Chart`는 Chart.yaml 내용이다.
- `_helpers.tpl`에 `define`으로 조각을 만들고 `include`로 재사용한다. `include` 끝의 `.`은 컨텍스트를 넘기는 것이다.
- `default`(비면 기본값), `toYaml | nindent N`(맵을 YAML로 펴서 N칸 들여쓰기).

## 동작 원리
- `image.tag`가 비면 `default`가 `appVersion`을 채운다.
- 값은 중첩 맵도 키 단위로 병합된다(prod에서 memory만 덮어쓰고 cpu 50m 유지).
- 같은 차트를 `dev`, `prod`로 두 번 설치했고, `instance` 레이블이 Service의 대상 Pod를 갈랐다(EndpointSlice 1개 대 3개).
- 템플릿의 없는 키(`replicaCnt`)는 에러 없이 빈 값이 되고, `lint`/`--strict`/`template`/서버 dry-run 모두 통과했다. 서버가 replicas 기본값 1을 채웠다.
- 셀렉터와 Pod 레이블이 다르면 쿠버네티스 서버가 거부했다(`selector does not match template labels`). `helm lint`가 못 잡는지는 추가 확인이 필요하다.
- `--wait`로 설치한 prod가 2.679s, 안 쓴 dev가 1.019s.

## 실습에서 한 것
- `Chart.yaml`, `values.yaml`, `_helpers.tpl`, Deployment, Service를 직접 작성하고 `helm lint`, `helm template`으로 렌더링 확인.
- `dev`/`prod` 릴리스를 만들어 `-f`와 `--set` 우선순위, 병합, 레이블에 따른 Service 선택을 확인.
- `/tmp` 복사본에 오타와 레이블 불일치를 일부러 넣고 `kubectl apply --dry-run=server`로 서버 반응을 관찰.

## Infrastructure 연결
Docker 이미지(모듈 5) → 차트(환경별 values: 이미지 태그, 복제본, 리소스) → 릴리스 → 쿠버네티스. 이 차트가 CI/CD(`helm upgrade --install`)의 배포 단위가 되고, 어떤 값을 values로 열지가 팀의 인터페이스(계약)다.

## 면접 포인트
- 레이블을 `_helpers.tpl`의 `include` 한 곳에서 정의하는 이유: 셀렉터와 Pod 레이블이 어긋나면 서버가 Deployment를 거부하거나 Service가 Pod를 못 찾는다. 한 조각을 두 곳에서 쓰면 한 번만 고쳐도 같이 바뀐다.
- 오타가 조용히 통과한 이유: Helm은 YAML만 만들고 값의 의도는 검사하지 않으며, 서버는 빈 `replicas`에 기본값 1을 채운다. 그래서 `required`와 `values.schema.json`(미적용)으로 렌더링 단계에서 실패하게 해야 한다.
- 템플릿의 키 오타는 `required`가 잡지만, 값 파일의 키 오타는 진짜 키가 기본값으로 남아 통과하므로 스키마가 필요하다.

## 내 말로 3줄 요약
1. 차트는 values를 템플릿에 넣어 YAML을 만드는 함수이고, `.Values`는 기본값에 `-f`, `--set`을 합친 값이며 `--set`이 우선순위다.
2. 레이블은 `_helpers.tpl`의 `include` 한 곳에서 만들어 셀렉터와 Pod 레이블이 어긋나지 않게 하고, 어긋나면 쿠버네티스 서버가 거부한다.
3. 값의 오타는 Helm도 서버도 막지 않아 조용히 기본값으로 배포되므로, `required`와 스키마, 배포 전 서버 dry-run으로 막아야 한다.
