# Lesson 4. ConfigMap과 Secret

## 핵심 개념
- ConfigMap: 민감하지 않은 설정을 key: value로 담는 객체. 값은 문자열이다.
- Secret: 민감한 값을 담는 객체. 기본 상태에서 base64로 인코딩될 뿐 암호화가 아니다.
- 주입 방식 2가지: 환경 변수(envFrom, 시작 시 고정)와 볼륨 마운트(키가 파일 이름, 값이 파일 내용).
- 설정을 이미지에 굽지 않고 밖으로 빼면 환경별로 이미지를 다시 빌드하지 않아도 되고, 비밀 값이 이미지 레이어에 남지 않는다.

## 동작 원리
- apply한 ConfigMap과 Secret은 API Server를 거쳐 etcd에 저장되고, Pod가 배정된 노드의 kubelet이 환경 변수로 넣거나 파일로 만들어 컨테이너에 붙인다.
- 서버가 추가하는 필드: creationTimestamp, resourceVersion, uid, last-applied-configuration 주석.
- 볼륨으로 붙은 파일은 평범한 파일이 아니라 심볼릭 링크였다(LOG_LEVEL -> ..data/LOG_LEVEL, ..data -> 시각이 붙은 폴더). 값이 바뀔 때 ..data 링크만 새 폴더로 바꾸는 구조로 보인다.
- 환경 변수는 컨테이너가 시작될 때 한 번 정해지므로 도중에 바뀌지 않는다.

## 실습에서 한 것
- 네임스페이스 lesson-04에 ConfigMap(LOG_LEVEL, MODEL_NAME), Secret(가짜 API_KEY), env와 볼륨 마운트를 함께 쓰는 Pod 작성.
- Secret: -o yaml의 data는 base64이고 base64 -d로 원문이 복원됨. describe는 20 bytes 같은 크기만 보여 줌.
- 관찰한 사실: apply로 만든 Secret의 last-applied-configuration 주석에 stringData 평문이 남아 있었다. describe는 이 주석을 보여 주지 않는다.
- 값 변경 실험(10초 간격, 1회 측정): apply 22:44:38 → 파일은 63초 초과 73초 이하에 새 값, 환경 변수는 3분 내내 그대로.

## Infrastructure 연결
- 같은 모델 서빙 이미지를 환경별로 모델 경로, 로그 레벨, 외부 API 키만 바꿔 배포하는 기반이다.
- Module 005의 --env, .env, 바인드 마운트가 env 주입과 볼륨 마운트로 이어진다.

## 면접 포인트
- ConfigMap과 Secret을 분리하는 이유: 설정을 이미지 밖에 두면 환경마다 이미지를 다시 빌드하지 않아도 되고, 민감한 값은 Secret으로 따로 두어 접근 권한(RBAC)과 노출 범위를 분리할 수 있다.
- Secret이 안전하지 않은 이유: 기본 상태에서는 base64 인코딩일 뿐이라 get 권한이 있으면 누구나 디코딩해 읽는다. apply로 만들면 last-applied 주석에 평문도 남는다. 완화책은 RBAC 최소화, 저장 암호화, 외부 시크릿 매니저다.
- 환경 변수와 볼륨 마운트의 차이: 환경 변수는 컨테이너 시작 시 정해져 ConfigMap을 바꿔도 반영되지 않아 Pod를 새로 만들어야 한다. 볼륨 파일은 kubelet이 동기화해 약 1분 뒤 바뀌었다(실측 63~73초).
- Secret을 다루는 설계: Git 밖에서 만든 Secret을 읽기 전용 파일로 마운트하고 RBAC를 최소화한다. 환경 변수보다 파일이 노출 경로가 적다. 위험은 get 권한자 노출, 로그 유출, 교체 지연이다.

## 내 말로 3줄 요약
1. ConfigMap은 일반 설정, Secret은 민감한 값을 담고, 둘 다 환경 변수나 볼륨 파일로 Pod에 주입해 이미지를 다시 빌드하지 않게 해 준다.
2. Secret은 base64일 뿐 암호화가 아니라서 RBAC와 저장 암호화, 공개 레포 금지가 필요하고, apply 주석에 평문이 남는다.
3. 환경 변수는 시작 시 고정되어 값을 바꾸려면 Pod를 새로 만들어야 하고, 볼륨 파일은 약 1분 뒤 갱신된다.
