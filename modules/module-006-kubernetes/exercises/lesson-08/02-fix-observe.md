# Lesson 8 Step B: 고치기

## 측정 조건
- 시각: 2026-11-29 16:15~16:18 (KST), 컨텍스트 kind-k8s-lab (--context 명시), 네임스페이스 lesson-08
- B-0(crash 샘플링, --previous 재시도, 컨트롤 플레인 Taints): 출력 없음 (미확인)

## Pod 3개의 apply 결과 (예측 vs 실제)
- imagepull (태그를 1.27.4-alpine으로): 예측 성공 / 실제 pod/imagepull configured (같은 Pod, AGE 5m51s로 이어짐, 직후 ErrImagePull, 약 17초 뒤 1/1 Running, RESTARTS 0)
- crash (command 삭제): 예측 실패 / 실제 실패
  - 원문: The Pod "crash" is invalid: spec: Forbidden: pod updates may not change fields other than `spec.containers[*].image`,`spec.initContainers[*].image`,`spec.activeDeadlineSeconds`,`spec.tolerations` (only additions to existing tolerations),`spec.terminationGracePeriodSeconds` (allow it to be set to 1 if it was previously negative)
  - 메시지 diff: Command ["sh","-c","echo model file not found; exit 1"] -> null
  - delete pod crash 후 apply: pod/crash created, 1/1 Running, AGE 3s
- pending (memory 100Gi -> 64Mi): 예측 실패(미검증이라 가능성 높음으로 예측) / 실제 실패, 위와 같은 Forbidden 메시지
  - 메시지 diff: Requests memory 100Gi -> 64Mi
  - delete pod pending 후 apply: pod/pending created, 34초 시점 1/1 Running

## 고친 뒤 관찰 (sleep 30 후)
- get pods: crash 1/1 Running RESTARTS 0 AGE 44s, imagepull 1/1 Running AGE 6m49s, pending 1/1 Running AGE 34s
- logs crash: nginx 시작 로그 (nginx/1.27.4, OS: Linux 6.6.87.2-microsoft-standard-WSL2, worker process 4개)
- exec crash -- ls /etc/nginx: conf.d, fastcgi.conf, fastcgi_params, mime.types, modules, nginx.conf, scgi_params, uwsgi_params (exec 성공)

## 한 줄 정리
- 만들어진 Pod에서 고칠 수 있는 필드는 에러 메시지 목록뿐이다 (containers/initContainers의 image, activeDeadlineSeconds, tolerations 추가, terminationGracePeriodSeconds). command와 resources.requests는 못 고치므로 지우고 다시 만든다
- Deployment는 Pod를 직접 고치지 않고 Pod 템플릿이 바뀌면 새 ReplicaSet으로 Pod를 새로 만들어 교체한다 (레슨 2의 롤링 업데이트에서 관찰)

## 사실과 가설 구분
- 사실: 위 관찰과 에러 원문 전부
- 해석: 컨테이너가 WSL2 커널을 공유한다는 것은 로그의 OS 줄과 Lesson 1의 커널 이름이 같은 데서 읽음
- 가설(미검증): imagepull이 새 이미지를 받아 재시작 없이 Running이 된 구체 과정

## 추가 확인 (2026-11-29 16:19 KST)
- describe node k8s-lab-control-plane의 Taints: node-role.kubernetes.io/control-plane:NoSchedule
- 해석: Step A의 pending FailedScheduling 메시지(0/2 nodes: 1 Insufficient memory, 1 node(s) had untolerated taint(s))에서 taint는 이 컨트롤 플레인 taint, Insufficient memory는 워커 노드를 가리킴
- 위 "B-0 ... 미확인" 중 Taints 항목은 이 출력으로 채움 (crash 샘플링과 --previous 재시도는 미확인 유지)
