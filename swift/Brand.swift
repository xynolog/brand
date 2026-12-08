// Written by generate.py from src/mark.svg and src/palette.toml. Edit those and run generate.sh, not this file.
import AppKit
import SwiftUI

/// Xynolog's colours. The mark's edge gradient runs from cyan to blue, on an ink tile.
public enum Brand {
  public static let blue = NSColor(srgbRed: 0x26 / 255, green: 0x76 / 255, blue: 0xff / 255, alpha: 1)
  public static let cyan = NSColor(srgbRed: 0x19 / 255, green: 0xe6 / 255, blue: 0xf2 / 255, alpha: 1)
  public static let ink = NSColor(srgbRed: 0x08 / 255, green: 0x0d / 255, blue: 0x19 / 255, alpha: 1)

  /// The app's tint.
  public static let accent = NSColor(name: "XynologAccent") { Brand.isDark($0) ? Brand.cyan : Brand.blue }
  /// Text and glyphs on a fill of the accent.
  public static let onAccent = NSColor(name: "XynologOnAccent") { Brand.isDark($0) ? Brand.ink : NSColor.white }

  /// An annotation's colour in the app, and on a picture, whose own colours are behind it.
  public struct MotivationColor: Sendable {
    public let app: NSColor
    public let picture: NSColor
  }

  /// What an annotation is for, by its W3C motivation.
  public enum Motivation {
    public static let highlighting = MotivationColor(app: NSColor.systemYellow, picture: NSColor.systemYellow)
    public static let commenting = MotivationColor(app: NSColor.labelColor, picture: NSColor.white)
    public static let assessing = MotivationColor(app: NSColor.systemRed, picture: NSColor.systemRed)
    public static let linking = MotivationColor(app: Brand.blue, picture: Brand.blue)
    public static let tagging = MotivationColor(app: NSColor.systemOrange, picture: NSColor.systemOrange)
  }

  /// What a state is.
  public enum Status {
    public static let error = NSColor.systemRed
    public static let warning = NSColor.systemOrange
    public static let success = Brand.accent
    public static let pending = NSColor.systemGray
  }

  private static func isDark(_ appearance: NSAppearance) -> Bool {
    appearance.bestMatch(from: [.aqua, .darkAqua]) == .darkAqua
  }
}

/// The accent and the states, for SwiftUI.
extension ShapeStyle where Self == Color {
  public static var accent: Color { Color(nsColor: Brand.accent) }
  public static var onAccent: Color { Color(nsColor: Brand.onAccent) }
  public static var error: Color { Color(nsColor: Brand.Status.error) }
  public static var warning: Color { Color(nsColor: Brand.Status.warning) }
  public static var success: Color { Color(nsColor: Brand.Status.success) }
  public static var pending: Color { Color(nsColor: Brand.Status.pending) }
}
