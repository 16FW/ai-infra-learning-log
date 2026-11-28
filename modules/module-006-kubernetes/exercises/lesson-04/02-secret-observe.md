# Lesson 4 Step B: Secret (가짜 값만 사용)

## 관찰
- apply: secret/app-secret created, type Opaque
- get -o yaml: stringData 없음, data.API_KEY = ZHVtbXktbm90LWEtcmVhbC1rZXk= (base64)
- base64 -d: dummy-not-a-real-key (원문 복원됨)
- describe secret: API_KEY: 20 bytes (값은 표시 안 됨), Annotations <none>
- get -o yaml의 annotations(last-applied-configuration)에 stringData 평문이 그대로 있음 (apply로 만든 경우)
- /etc/secret: 파일이 심볼릭 링크(API_KEY -> ..data/API_KEY), 폴더 권한 drwxrwxrwt (이유 미확인)

## 예측 vs 실제 (Q2)
- 예측: base64일 뿐 암호화가 아니고, get 권한이 있으면 누구나 읽는다.
- 실제: 일치. base64 -d 한 줄로 원문 복원. describe는 크기만, -o yaml은 base64, 주석에는 평문.

## 사실과 가설
- 사실: 위 관찰 전부
- 가설(미검증): etcd 저장 시 암호화 여부(이 클러스터 설정은 확인하지 않음), /etc/secret 폴더 권한 이유
