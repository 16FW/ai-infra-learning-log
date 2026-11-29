# Lesson 6. Helm 기초

## 핵심 개념
- Chart: 템플릿과 기본값을 묶은 패키지(설계도). Release: 차트를 클러스터에 설치한 결과 하나. Revision: 릴리스의 변경 이력 한 칸.
- values: 차트의 기본값을 환경별 파일(`-f`)로 덮어쓴다. 값은 키 단위로 병합된다(repository는 기본값, tag만 덮어씀).
- `helm template`은 렌더링만 하고 클러스터에 아무것도 만들지 않는다.

## 동작 원리
- install/upgrade/rollback마다 리비전이 1씩 늘고, 리비전마다 Secret(`sh.helm.release.v1.<릴리스>.v<N>`, type `helm.sh/release.v1`)이 릴리스 네임스페이스에 저장된다. 서버 프로세스는 없다.
- 롤백은 과거로 가는 게 아니라 옛 리비전 내용을 새 리비전(3)으로 다시 적용한다.
- 상태 `deployed`는 Pod Ready와 다르다(설치 직후 Pod 0/1인데 deployed). 
- `image.tag`가 비면 appVersion을 쓴다.

## 실습에서 한 것
- `helm create hello`로 차트 구조를 읽고 `helm lint`, `helm template`으로 렌더링 확인.
- values-dev/prod로 install → upgrade → rollback 1, history 1/2/3 확인.
- 릴리스 Secret 3개 = 리비전 3개 확인(값은 열지 않고 `describe`만 사용).

## Infrastructure 연결
Docker 이미지 → 차트 → 환경별 values → 릴리스 → 쿠버네티스. 모델 서빙을 dev/prod에 같은 템플릿으로 배포하고, 릴리스 단위로 롤백한다.

## 면접 포인트
- 환경별 YAML 복사 대신 values 파일: 템플릿이 한 벌이라 구조 변경을 한 곳만 고치고, 릴리스 단위로 업그레이드/롤백 이력이 남는다. 위험은 prod에 dev 값이 들어가는 실수라서 `helm template`/`--dry-run`과 명시적 릴리스·네임스페이스로 줄인다.
- 롤백이 새 리비전이 되는 이유: 이력이 끊기지 않아 무엇이 언제 바뀌었는지 추적되고, 롤백 자체도 되돌릴 수 있다. 데이터(PVC, DB)는 되돌리지 않는다.
- 값 파일에 비밀을 넣으면 릴리스 Secret에 저장될 수 있어 설정만 둔다.

## 내 말로 3줄 요약
1. Helm은 쿠버네티스 리소스 묶음을 릴리스 단위로 설치·업그레이드·롤백하는 도구이고, 환경별로 바뀌는 값은 values 파일로 나눈다.
2. 릴리스의 변경 이력은 릴리스 네임스페이스의 Secret에 리비전마다 저장되고, 롤백은 옛 리비전 내용을 새 리비전으로 다시 적용한다.
3. 운영에서는 prod에 dev 값이 들어가는 실수를 조심해야 하고, `helm template`/`--dry-run`과 릴리스·네임스페이스 명시로 줄인다.
