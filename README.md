# SKURI Taxi

> 성결대학교 학생을 위한 택시 동승, 공지, 커뮤니티, 채팅, 캠퍼스 생활 정보 통합 모바일 앱

![React Native](https://img.shields.io/badge/React_Native-0.85.3-61DAFB?logo=react&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-5.8.3-3178C6?logo=typescript&logoColor=white)
![Spring API](https://img.shields.io/badge/Backend-Spring%20Boot-6DB33F?logo=spring&logoColor=white)
![Firebase Auth](https://img.shields.io/badge/Auth-Firebase-FFCA28?logo=firebase&logoColor=black)
![Android 2.1.3](https://img.shields.io/badge/Android-2.1.3-blue)
![iOS 2.1.2](https://img.shields.io/badge/iOS-2.1.2-blue)

<p>
  <a href="https://apps.apple.com/kr/app/스쿠리-skuri/id6754636203">
    <img src="https://img.shields.io/badge/App_Store-Download-0D96F6?logo=app-store&logoColor=white" alt="App Store" />
  </a>
  <a href="https://play.google.com/store/apps/details?id=com.jisung.sktaxi">
    <img src="https://img.shields.io/badge/Google_Play-Download-414141?logo=google-play&logoColor=white" alt="Google Play" />
  </a>
</p>

---

## 프로젝트 소개

SKURI Taxi는 성결대학교 학생을 위한 캠퍼스 라이프 앱이다.

- 택시 동승: 파티 생성/참여, 실시간 상태 동기화, 파티 채팅, 정산
- 학교 공지: 공지 목록/상세, 읽음/좋아요/댓글
- 커뮤니티: 게시글, 댓글, 좋아요, 북마크, 이미지 첨부
- 채팅: 공개 채팅방, 파티 채팅, 마인크래프트 공개방 연동
- 캠퍼스 정보: 시간표, 학사 일정, 학식, 캠퍼스 배너, 마인크래프트 서버 정보

대상 사용자는 `@sungkyul.ac.kr` 계정을 가진 성결대학교 학생이다.

## 현재 아키텍처

이 저장소는 React Native 앱 저장소다. 핵심 도메인 데이터의 런타임 source of truth는 Spring 백엔드(`/Users/jisung/skuri-backend`)이며, 프론트는 REST + SSE + STOMP 조합으로 서버 상태를 반영한다.

Firebase는 완전히 제거된 것이 아니라 다음 용도로 계속 사용한다.

- Firebase Auth: 로그인 및 Firebase ID Token 발급
- Firebase Messaging: 디바이스 권한/토큰 관리
- Firebase Analytics / Crashlytics: 앱 분석과 오류 수집

즉, 현재 구조는 "Firebase 직접 CRUD 앱"이 아니라 "Firebase 인증을 유지한 React Native + Spring API 앱"이다.

## 기술 스택

### 프론트엔드

- React Native `0.85.3`
- React `19.2.3`
- TypeScript `5.8.3`
- React Navigation v7
- Axios 기반 HTTP client
- SSE(`xhrSseStream`) + native WebSocket 기반 STOMP(`MinimalStompClient`) 실시간 통신
- Reanimated, Gesture Handler, Gorhom Bottom Sheet
- react-native-maps, react-native-webview, react-native-image-picker

### 백엔드 연동

- 기본 REST base URL: `https://api.skuri.kr`
- WebSocket endpoint: `/ws` + RN native `/ws-native`
- 인증: `Authorization: Bearer <firebase_id_token>`
- 자세한 서버 구현/운영 문서: `/Users/jisung/skuri-backend/README.md`

## 저장소 구조

```text
src/
├── app/              앱 bootstrap, guards, navigation, providers
├── di/               Repository DI 경계
├── features/         auth, taxi, chat, board, notice, campus, minecraft, user 등
├── shared/           공용 API, realtime, hooks, UI, design system, firebase wrapper
└── ...

docs/
├── admob-store-privacy-submission-checklist.md AdMob 앱 버전 제출 전 스토어 개인정보 공개 체크리스트
├── project/          프로젝트 개요 문서
├── spring-migration/ Spring 전환/계약/운영 문서
├── references/legacy 레거시 Firebase 구조/운영 스크립트 참고자료
└── 법적문서/         약관/개인정보처리방침 등
```

현재 기본 repository wiring은 대부분 Spring 구현을 사용한다. 예외는 인증(`FirebaseAuthRepository`)과 일부 feature-local composition helper뿐이다.

## 개발 환경

### 사전 요건

- Node.js `^20.19.4 || ^22.13.0 || ^24.3.0 || >= 25.0.0` (`package.json` 기준)
- npm (`package-lock.json` 사용)
- Java 21
- Android Studio / Android SDK
- Xcode, CocoaPods, Bundler
- 실행 중인 백엔드(로컬 또는 운영)

### Android 16 KB 페이지 호환성 확인

AsyncStorage가 가져오는 `androidx.sqlite:sqlite-bundled` 2.6.0은 64비트 `libsqliteJni.so`의 읽기 전용 영역(GNU_RELRO)과 쓰기 데이터가 같은 16 KB 페이지에 들어간다. Android 앱에만 2.6.2 이상을 요청한다. 상위 의존성이 호환 버전을 선택하게 되면 제약을 제거한 상태로 아래 검사를 다시 수행한다.

저장소 루트에서 Release AAB와 APK를 빌드한 뒤 Python 3 표준 라이브러리와 Android SDK Build Tools로 검사한다.

```sh
./android/gradlew -p android :app:dependencyInsight --configuration releaseRuntimeClasspath --dependency androidx.sqlite:sqlite-bundled
python3 -B -m unittest scripts/__tests__/test_android_16kb.py
python3 -B scripts/verify_android_16kb.py android/app/build/outputs/bundle/release/app-release.aab android/app/build/outputs/apk/release/app-release.apk
"$ANDROID_HOME/build-tools/36.0.0/zipalign" -c -P 16 -v 4 android/app/build/outputs/apk/release/app-release.apk
```

스크립트는 각 파일의 arm64-v8a·x86_64 라이브러리에서 LOAD와 GNU_RELRO를 검사한다. APK 내부 파일 정렬은 `zipalign`으로, AAB의 패키징 설정은 `bundletool dump config --bundle=경로`에서 `PAGE_ALIGNMENT_16K`로 확인한다. [Android 16 KB 가이드](https://developer.android.com/guide/practices/page-sizes)를 참고한다.

에뮬레이터 두 대에서 `adb -s <serial> shell getconf PAGE_SIZE`가 각각 4096과 16384인지 확인한다. 이전 버전에서 공지 검색어와 시간표 색상을 저장하고 같은 서명의 새 APK를 데이터 삭제 없이 덮어 설치한다. 기존 값이 유지되고, 새로 저장한 값도 앱을 다시 열었을 때 남아 있는지 확인한다.

### iOS 빌드 준비

`Podfile` 또는 `Podfile.lock` 변경을 받은 뒤 저장소 루트에서 `cd ios && bundle exec pod install`을 실행한다. CocoaPods가 Pods 프로젝트를 갱신할 때 `post_install`에서 최소 배포 대상이 iOS 16.0 미만인 리소스 번들을 16.0으로 맞춘다.

### iOS Release 확인

iOS 27 SDK로 빌드한 앱은 단일 `UIWindowScene`으로 시작한다. `AppDelegate`에서 Firebase를 초기화하고 `SceneDelegate`에서 React Native와 창을 연결한다. 아카이브의 앱 `Info.plist`에 `SKTaxi.SceneDelegate`가 등록되어 있는지 확인한다.

1. 같은 Release 빌드를 iPhone 18 Pro와 iPhone Duo에서 실행한다. Duo에서 접고 펼쳤을 때 로그인 버튼과 안내 링크에 접근할 수 있는지 확인한다.
2. 앱을 종료한 상태와 실행 중인 상태에서 각각 공유 링크를 연다. 로그인 후 링크가 가리키는 화면까지 이동하는지 확인한다.
3. Google 로그인 완료 후 앱으로 돌아오는지 확인한다. 알림을 허용한 실기기에서 일반 푸시와 앱이 종료된 상태에서 누른 푸시가 목적 화면을 여는지 확인한다.

### Android Release DEX 최적화 확인

Release는 `proguard-android-optimize.txt`와 라이브러리가 제공하는 규칙을 함께 사용한다. 패키지 전체를 보존하면 최적화가 제한된다. JNI·리플렉션을 사용하는 기능이 실패하면 매핑으로 원인을 확인하고 `android/app/proguard-rules.pro`에 필요한 클래스나 메서드만 추가한다.

Android Firebase Auth 24.0.1은 Google Play 서비스 내부 패키지 전체를 보존한다. [24.1.0에서 이 규칙이 제거](https://firebase.google.com/support/release-notes/android)되어 앱에서 해당 버전 이상을 요청한다. React Native Firebase 갱신 시 제약 없이도 호환 버전이 선택되면 제약을 제거하고 로그인과 아래 지표를 다시 확인한다.

```sh
# 스토어에 올리지 않는 로컬 검증용 빌드에서만 매핑 업로드를 제외한다.
./android/gradlew -p android :app:bundleRelease -x :app:uploadCrashlyticsMappingFileRelease
android analyze --analysis=optimization android/app/build/outputs/bundle/release/app-release.aab
```

1. [Android CLI](https://developer.android.com/tools/agents/android-cli/commands/analyze)로 실제 Release AAB의 비압축 DEX 크기와 축소·최적화·난독화 비율을 기록한다. 스쿠리의 내부 목표는 세 지표 각각 40% 이상이다. [Google Play 기준](https://developer.android.com/google/play/vitals/code-optimization)은 일반 앱에서 비압축 DEX 합계가 10 MB 이상일 때 각각 25% 이상이다.
2. AGP 8.12.0~8.12.2에는 통계가 잘못 기록될 수 있는 문제가 있어 8.12.3으로 지정했다. 빌드 도구 변경 시 AAB의 `r8.json` 통계와 DEX 체크섬 일치 여부를 다시 확인한다. 통계가 없을 때 표시되는 매핑 기반 추정치와 R8 통계를 구분한다.
3. 같은 빌드의 `android/app/build/outputs/mapping/release/mapping.txt`를 보관하고, 실제 배포 빌드에서는 Crashlytics 매핑 업로드를 확인한다. Release 앱에서 Google 로그인, 지도와 동시 위치 조회, 푸시 수신과 이동, WebView, 화면 전환과 제스처를 확인한다.
