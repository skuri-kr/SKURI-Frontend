import UIKit
import UserNotifications
import GoogleSignIn
import React
import React_RCTAppDelegate
import ReactAppDependencyProvider
import RNBootSplash

final class SceneDelegate: UIResponder, UIWindowSceneDelegate {
  var window: UIWindow?

  private let reactNativeDelegate = ReactNativeDelegate()
  private var reactNativeFactory: RCTReactNativeFactory?

  func scene(
    _ scene: UIScene,
    willConnectTo session: UISceneSession,
    options connectionOptions: UIScene.ConnectionOptions
  ) {
    guard let windowScene = scene as? UIWindowScene,
          let appDelegate = UIApplication.shared.delegate as? AppDelegate else { return }

    reactNativeDelegate.dependencyProvider = RCTAppDependencyProvider()
    let factory = RCTReactNativeFactory(delegate: reactNativeDelegate)
    reactNativeFactory = factory

    let window = UIWindow(windowScene: windowScene)
    self.window = window
    appDelegate.window = window

    // React Native 0.85 reads the cold-start link from launchOptions.
    var launchOptions: [UIApplication.LaunchOptionsKey: Any] = [:]
    let schemeURL = connectionOptions.urlContexts.first {
      !GIDSignIn.sharedInstance.handle($0.url)
    }?.url
    let universalLink = connectionOptions.userActivities.first {
      $0.activityType == NSUserActivityTypeBrowsingWeb && $0.webpageURL != nil
    }?.webpageURL
    if let url = schemeURL ?? universalLink {
      launchOptions[.url] = url
    }

    forwardNotificationResponse(connectionOptions.notificationResponse)
    factory.startReactNative(withModuleName: "SKTaxi", in: window, launchOptions: launchOptions)
  }

  func scene(_ scene: UIScene, openURLContexts urlContexts: Set<UIOpenURLContext>) {
    for context in urlContexts where !GIDSignIn.sharedInstance.handle(context.url) {
      _ = RCTLinkingManager.application(UIApplication.shared, open: context.url, options: [:])
    }
  }

  func scene(_ scene: UIScene, continue userActivity: NSUserActivity) {
    _ = RCTLinkingManager.application(
      UIApplication.shared,
      continue: userActivity,
      restorationHandler: { _ in }
    )
  }

  private func forwardNotificationResponse(_ response: UNNotificationResponse?) {
    guard let response else { return }
    let notificationCenter = UNUserNotificationCenter.current()
    // Firebase Messaging receives scene-launch taps through its existing notification delegate.
    notificationCenter.delegate?.userNotificationCenter?(
      notificationCenter,
      didReceive: response,
      withCompletionHandler: {}
    )
  }
}

private final class ReactNativeDelegate: RCTDefaultReactNativeFactoryDelegate {
  override func customize(_ rootView: RCTRootView) {
    super.customize(rootView)
    RNBootSplash.initWithStoryboard("BootSplash", rootView: rootView)
  }

  override func sourceURL(for bridge: RCTBridge) -> URL? {
    bundleURL()
  }

  override func bundleURL() -> URL? {
#if DEBUG
    RCTBundleURLProvider.sharedSettings().jsBundleURL(forBundleRoot: "index")
#else
    Bundle.main.url(forResource: "main", withExtension: "jsbundle")
#endif
  }
}
