# GitHub 관리 플레이북

이 레포는 프로필 화면이자 관리 시스템이에요. 원칙은 하나예요. **`data/profile.yml`만 고치고, 나머지는 자동으로 만든다.**

## 1. 프로젝트나 경험이 하나 끝났을 때

1. **레포 정리**
   - 공개 여부를 정해요. 팀 레포면 팀원 동의를 먼저 받아요.
   - 설명 한 줄에 결과 숫자를 넣어요. 예: `… — inspecting the top 10% caught 14 of 17 defects`
   - 토픽은 3~5개, 소문자와 하이픈만 써요.
2. **README 작성**
   - [`templates/PROJECT_README.md`](../templates/PROJECT_README.md)를 복사해서 결과표, 내 역할, 재현 방법을 채워요.
   - 남의 레포를 포크한 거면 원문은 두고, 맨 위에 "About this fork" 블록만 추가해요.
3. **프로필 반영**
   - `data/profile.yml`의 `columns`에 한 줄을 추가해요. 수상은 Competitions & awards에, 나머지는 Projects에 넣어요.
   - 비공개 프로젝트는 `private: true`를 달고 링크를 빼요.
   - 한 칸에 7개가 넘으면 약한 것부터 빼요.
   - push하면 "Build README" Action이 README와 칩을 다시 만들어요.
4. **고정 6개 재검토**
   - 교체 기준은 두 가지예요. 결과 숫자가 더 강한가, 지금 지원하는 직무와 더 가까운가.
   - 고정 설정은 프로필 화면의 "Customize your pins"에서 해요.
5. **CV 업데이트**: `cv/Junseop_Kim_CV.pdf`를 교체해요.

## 2. 매달 1일

"Monthly GitHub review" 이슈가 자동으로 열려요. 체크리스트와 깨진 링크 목록이 들어 있어요. 다 처리하면 이슈를 닫아요.

## 3. 숫자 규칙

- 레포 안의 결과 파일이나 증명서로 확인되는 숫자만 써요.
- 수상하지 않은 대회는 결과 칸을 비워 둬요.
- 진행 중인 건 "Preparing / In progress"로만 써요.

## 4. Claude에게 맡길 때

이 한 줄이면 돼요.

> 깃헙 플레이북(Junseop1228/Junseop1228의 docs/PLAYBOOK.md)대로 `<프로젝트 이름>` 반영해줘. 레포는 `<주소>`야.

## 5. 커밋 이메일

- 커밋 이메일은 GitHub 계정에 인증된 주소여야 기여 기록(잔디)에 잡혀요.
- 확인 명령: `git config --global user.email`
