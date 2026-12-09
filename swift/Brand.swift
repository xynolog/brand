// Written by generate.py from src/mark.svg and src/palette.toml. Edit those and run generate.sh, not this file.
import AppKit
import SwiftUI

/// Xynolog's colours. The mark's edge gradient runs from cyan to blue, on an ink tile.
public enum Brand {
  public static let blue = NSColor(srgbRed: 0x26 / 255, green: 0x76 / 255, blue: 0xff / 255, alpha: 1)
  public static let cyan = NSColor(srgbRed: 0x19 / 255, green: 0xe6 / 255, blue: 0xf2 / 255, alpha: 1)
  public static let ink = NSColor(srgbRed: 0x08 / 255, green: 0x0d / 255, blue: 0x19 / 255, alpha: 1)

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
    public static let pending = NSColor.systemGray
  }

  /// A colour scheme a window can take: the window's background, the sidebar's, and the text,
  /// each the platform's own or the scheme's; the accent, which is the tint and what succeeds;
  /// and text and glyphs on a fill of the accent. A theme is its name.
  public struct Theme: Equatable, Sendable {
    public let name: ThemeName
    public let title: String
    public let appearances: Appearances
    public let background: Paint
    public let sidebar: Paint
    public let text: Paint
    public let accent: NSColor
    public let onAccent: NSColor

    public static func == (lhs: Theme, rhs: Theme) -> Bool { lhs.name == rhs.name }
  }

  /// The appearances a theme is made for: both, or the only one, which its windows take.
  public enum Appearances: Sendable {
    case lightAndDark, lightOnly, darkOnly
  }

  /// A part of a window a theme colours, or leaves to the platform.
  public enum Paint: Sendable {
    case platform
    case colour(NSColor)
  }

  /// The themes, in the order they are offered.
  public enum ThemeName: String, CaseIterable, Codable, Sendable {
    case `default`, xynolog, solarized, gruvbox, nord, dracula, rustic, victorian, cyberpunk, sepia, botanical

    public var theme: Theme {
      switch self {
      case .default: Themes.`default`
      case .xynolog: Themes.xynolog
      case .solarized: Themes.solarized
      case .gruvbox: Themes.gruvbox
      case .nord: Themes.nord
      case .dracula: Themes.dracula
      case .rustic: Themes.rustic
      case .victorian: Themes.victorian
      case .cyberpunk: Themes.cyberpunk
      case .sepia: Themes.sepia
      case .botanical: Themes.botanical
      }
    }
  }

  private enum Themes {
    static let `default` = Theme(
      name: .default, title: "Default", appearances: .lightAndDark,
      background: .platform,
      sidebar: .platform,
      text: .platform,
      accent: NSColor(name: nil) { Brand.isDark($0) ? Brand.cyan : Brand.blue },
      onAccent: NSColor(name: nil) { Brand.isDark($0) ? Brand.ink : NSColor.white })
    static let xynolog = Theme(
      name: .xynolog, title: "Xynolog", appearances: .lightAndDark,
      background: .colour(NSColor(name: nil) { Brand.isDark($0) ? Brand.ink : NSColor.white }),
      sidebar: .colour(NSColor(name: nil) { Brand.isDark($0) ? NSColor.black : NSColor.white }),
      text: .colour(NSColor(name: nil) { Brand.isDark($0) ? NSColor.white : NSColor.black }),
      accent: NSColor(name: nil) { Brand.isDark($0) ? Brand.cyan : Brand.blue },
      onAccent: NSColor(name: nil) { Brand.isDark($0) ? Brand.ink : NSColor.white })
    static let solarized = Theme(
      name: .solarized, title: "Solarized", appearances: .lightAndDark,
      background: .colour(NSColor(name: nil) { Brand.isDark($0) ? NSColor(srgbRed: 0x00 / 255, green: 0x2b / 255, blue: 0x36 / 255, alpha: 1) : NSColor(srgbRed: 0xfd / 255, green: 0xf6 / 255, blue: 0xe3 / 255, alpha: 1) }),
      sidebar: .colour(NSColor(name: nil) { Brand.isDark($0) ? NSColor(srgbRed: 0x07 / 255, green: 0x36 / 255, blue: 0x42 / 255, alpha: 1) : NSColor(srgbRed: 0xee / 255, green: 0xe8 / 255, blue: 0xd5 / 255, alpha: 1) }),
      text: .colour(NSColor(name: nil) { Brand.isDark($0) ? NSColor(srgbRed: 0x83 / 255, green: 0x94 / 255, blue: 0x96 / 255, alpha: 1) : NSColor(srgbRed: 0x65 / 255, green: 0x7b / 255, blue: 0x83 / 255, alpha: 1) }),
      accent: NSColor(srgbRed: 0x26 / 255, green: 0x8b / 255, blue: 0xd2 / 255, alpha: 1),
      onAccent: NSColor(srgbRed: 0xfd / 255, green: 0xf6 / 255, blue: 0xe3 / 255, alpha: 1))
    static let gruvbox = Theme(
      name: .gruvbox, title: "Gruvbox", appearances: .lightAndDark,
      background: .colour(NSColor(name: nil) { Brand.isDark($0) ? NSColor(srgbRed: 0x28 / 255, green: 0x28 / 255, blue: 0x28 / 255, alpha: 1) : NSColor(srgbRed: 0xfb / 255, green: 0xf1 / 255, blue: 0xc7 / 255, alpha: 1) }),
      sidebar: .colour(NSColor(name: nil) { Brand.isDark($0) ? NSColor(srgbRed: 0x3c / 255, green: 0x38 / 255, blue: 0x36 / 255, alpha: 1) : NSColor(srgbRed: 0xeb / 255, green: 0xdb / 255, blue: 0xb2 / 255, alpha: 1) }),
      text: .colour(NSColor(name: nil) { Brand.isDark($0) ? NSColor(srgbRed: 0xeb / 255, green: 0xdb / 255, blue: 0xb2 / 255, alpha: 1) : NSColor(srgbRed: 0x3c / 255, green: 0x38 / 255, blue: 0x36 / 255, alpha: 1) }),
      accent: NSColor(name: nil) { Brand.isDark($0) ? NSColor(srgbRed: 0x83 / 255, green: 0xa5 / 255, blue: 0x98 / 255, alpha: 1) : NSColor(srgbRed: 0x07 / 255, green: 0x66 / 255, blue: 0x78 / 255, alpha: 1) },
      onAccent: NSColor(name: nil) { Brand.isDark($0) ? NSColor(srgbRed: 0x28 / 255, green: 0x28 / 255, blue: 0x28 / 255, alpha: 1) : NSColor(srgbRed: 0xfb / 255, green: 0xf1 / 255, blue: 0xc7 / 255, alpha: 1) })
    static let nord = Theme(
      name: .nord, title: "Nord", appearances: .darkOnly,
      background: .colour(NSColor(srgbRed: 0x2e / 255, green: 0x34 / 255, blue: 0x40 / 255, alpha: 1)),
      sidebar: .colour(NSColor(srgbRed: 0x3b / 255, green: 0x42 / 255, blue: 0x52 / 255, alpha: 1)),
      text: .colour(NSColor(srgbRed: 0xd8 / 255, green: 0xde / 255, blue: 0xe9 / 255, alpha: 1)),
      accent: NSColor(srgbRed: 0x88 / 255, green: 0xc0 / 255, blue: 0xd0 / 255, alpha: 1),
      onAccent: NSColor(srgbRed: 0x2e / 255, green: 0x34 / 255, blue: 0x40 / 255, alpha: 1))
    static let dracula = Theme(
      name: .dracula, title: "Dracula", appearances: .lightAndDark,
      background: .colour(NSColor(name: nil) { Brand.isDark($0) ? NSColor(srgbRed: 0x28 / 255, green: 0x2a / 255, blue: 0x36 / 255, alpha: 1) : NSColor(srgbRed: 0xff / 255, green: 0xfb / 255, blue: 0xeb / 255, alpha: 1) }),
      sidebar: .colour(NSColor(name: nil) { Brand.isDark($0) ? NSColor(srgbRed: 0x21 / 255, green: 0x22 / 255, blue: 0x2c / 255, alpha: 1) : NSColor(srgbRed: 0xde / 255, green: 0xdc / 255, blue: 0xcf / 255, alpha: 1) }),
      text: .colour(NSColor(name: nil) { Brand.isDark($0) ? NSColor(srgbRed: 0xf8 / 255, green: 0xf8 / 255, blue: 0xf2 / 255, alpha: 1) : NSColor(srgbRed: 0x1f / 255, green: 0x1f / 255, blue: 0x1f / 255, alpha: 1) }),
      accent: NSColor(name: nil) { Brand.isDark($0) ? NSColor(srgbRed: 0xbd / 255, green: 0x93 / 255, blue: 0xf9 / 255, alpha: 1) : NSColor(srgbRed: 0x64 / 255, green: 0x4a / 255, blue: 0xc9 / 255, alpha: 1) },
      onAccent: NSColor(name: nil) { Brand.isDark($0) ? NSColor(srgbRed: 0x28 / 255, green: 0x2a / 255, blue: 0x36 / 255, alpha: 1) : NSColor(srgbRed: 0xff / 255, green: 0xfb / 255, blue: 0xeb / 255, alpha: 1) })
    static let rustic = Theme(
      name: .rustic, title: "Rustic", appearances: .lightAndDark,
      background: .colour(NSColor(name: nil) { Brand.isDark($0) ? NSColor(srgbRed: 0x2a / 255, green: 0x21 / 255, blue: 0x1b / 255, alpha: 1) : NSColor(srgbRed: 0xf2 / 255, green: 0xe9 / 255, blue: 0xd8 / 255, alpha: 1) }),
      sidebar: .colour(NSColor(name: nil) { Brand.isDark($0) ? NSColor(srgbRed: 0x21 / 255, green: 0x19 / 255, blue: 0x13 / 255, alpha: 1) : NSColor(srgbRed: 0xe5 / 255, green: 0xd6 / 255, blue: 0xbb / 255, alpha: 1) }),
      text: .colour(NSColor(name: nil) { Brand.isDark($0) ? NSColor(srgbRed: 0xea / 255, green: 0xdc / 255, blue: 0xc4 / 255, alpha: 1) : NSColor(srgbRed: 0x3b / 255, green: 0x2a / 255, blue: 0x1e / 255, alpha: 1) }),
      accent: NSColor(name: nil) { Brand.isDark($0) ? NSColor(srgbRed: 0xb3 / 255, green: 0xc2 / 255, blue: 0x7a / 255, alpha: 1) : NSColor(srgbRed: 0x55 / 255, green: 0x68 / 255, blue: 0x2a / 255, alpha: 1) },
      onAccent: NSColor(name: nil) { Brand.isDark($0) ? NSColor(srgbRed: 0x2a / 255, green: 0x21 / 255, blue: 0x1b / 255, alpha: 1) : NSColor(srgbRed: 0xf2 / 255, green: 0xe9 / 255, blue: 0xd8 / 255, alpha: 1) })
    static let victorian = Theme(
      name: .victorian, title: "Victorian", appearances: .lightAndDark,
      background: .colour(NSColor(name: nil) { Brand.isDark($0) ? NSColor(srgbRed: 0x23 / 255, green: 0x15 / 255, blue: 0x19 / 255, alpha: 1) : NSColor(srgbRed: 0xf4 / 255, green: 0xed / 255, blue: 0xdc / 255, alpha: 1) }),
      sidebar: .colour(NSColor(name: nil) { Brand.isDark($0) ? NSColor(srgbRed: 0x1a / 255, green: 0x0f / 255, blue: 0x13 / 255, alpha: 1) : NSColor(srgbRed: 0xe8 / 255, green: 0xdc / 255, blue: 0xc2 / 255, alpha: 1) }),
      text: .colour(NSColor(name: nil) { Brand.isDark($0) ? NSColor(srgbRed: 0xec / 255, green: 0xdc / 255, blue: 0xc0 / 255, alpha: 1) : NSColor(srgbRed: 0x2b / 255, green: 0x1a / 255, blue: 0x22 / 255, alpha: 1) }),
      accent: NSColor(name: nil) { Brand.isDark($0) ? NSColor(srgbRed: 0x6f / 255, green: 0xb8 / 255, blue: 0xb4 / 255, alpha: 1) : NSColor(srgbRed: 0x1d / 255, green: 0x66 / 255, blue: 0x70 / 255, alpha: 1) },
      onAccent: NSColor(name: nil) { Brand.isDark($0) ? NSColor(srgbRed: 0x23 / 255, green: 0x15 / 255, blue: 0x19 / 255, alpha: 1) : NSColor(srgbRed: 0xf4 / 255, green: 0xed / 255, blue: 0xdc / 255, alpha: 1) })
    static let cyberpunk = Theme(
      name: .cyberpunk, title: "Cyberpunk", appearances: .darkOnly,
      background: .colour(NSColor(srgbRed: 0x0d / 255, green: 0x02 / 255, blue: 0x21 / 255, alpha: 1)),
      sidebar: .colour(NSColor(srgbRed: 0x16 / 255, green: 0x05 / 255, blue: 0x36 / 255, alpha: 1)),
      text: .colour(NSColor(srgbRed: 0xd6 / 255, green: 0xf6 / 255, blue: 0xff / 255, alpha: 1)),
      accent: NSColor(srgbRed: 0xff / 255, green: 0x38 / 255, blue: 0xd1 / 255, alpha: 1),
      onAccent: NSColor(srgbRed: 0x0d / 255, green: 0x02 / 255, blue: 0x21 / 255, alpha: 1))
    static let sepia = Theme(
      name: .sepia, title: "Sepia", appearances: .lightAndDark,
      background: .colour(NSColor(name: nil) { Brand.isDark($0) ? NSColor(srgbRed: 0x2b / 255, green: 0x22 / 255, blue: 0x18 / 255, alpha: 1) : NSColor(srgbRed: 0xf3 / 255, green: 0xe9 / 255, blue: 0xd2 / 255, alpha: 1) }),
      sidebar: .colour(NSColor(name: nil) { Brand.isDark($0) ? NSColor(srgbRed: 0x22 / 255, green: 0x1a / 255, blue: 0x12 / 255, alpha: 1) : NSColor(srgbRed: 0xe6 / 255, green: 0xd8 / 255, blue: 0xb8 / 255, alpha: 1) }),
      text: .colour(NSColor(name: nil) { Brand.isDark($0) ? NSColor(srgbRed: 0xe8 / 255, green: 0xd9 / 255, blue: 0xb8 / 255, alpha: 1) : NSColor(srgbRed: 0x3a / 255, green: 0x2a / 255, blue: 0x18 / 255, alpha: 1) }),
      accent: NSColor(name: nil) { Brand.isDark($0) ? NSColor(srgbRed: 0x94 / 255, green: 0xb3 / 255, blue: 0xc9 / 255, alpha: 1) : NSColor(srgbRed: 0x2f / 255, green: 0x4f / 255, blue: 0x6f / 255, alpha: 1) },
      onAccent: NSColor(name: nil) { Brand.isDark($0) ? NSColor(srgbRed: 0x2b / 255, green: 0x22 / 255, blue: 0x18 / 255, alpha: 1) : NSColor(srgbRed: 0xf3 / 255, green: 0xe9 / 255, blue: 0xd2 / 255, alpha: 1) })
    static let botanical = Theme(
      name: .botanical, title: "Botanical", appearances: .lightAndDark,
      background: .colour(NSColor(name: nil) { Brand.isDark($0) ? NSColor(srgbRed: 0x13 / 255, green: 0x20 / 255, blue: 0x19 / 255, alpha: 1) : NSColor(srgbRed: 0xee / 255, green: 0xf3 / 255, blue: 0xe7 / 255, alpha: 1) }),
      sidebar: .colour(NSColor(name: nil) { Brand.isDark($0) ? NSColor(srgbRed: 0x0d / 255, green: 0x18 / 255, blue: 0x12 / 255, alpha: 1) : NSColor(srgbRed: 0xdc / 255, green: 0xe7 / 255, blue: 0xd0 / 255, alpha: 1) }),
      text: .colour(NSColor(name: nil) { Brand.isDark($0) ? NSColor(srgbRed: 0xd9 / 255, green: 0xe8 / 255, blue: 0xd2 / 255, alpha: 1) : NSColor(srgbRed: 0x1e / 255, green: 0x33 / 255, blue: 0x23 / 255, alpha: 1) }),
      accent: NSColor(name: nil) { Brand.isDark($0) ? NSColor(srgbRed: 0xd7 / 255, green: 0x9b / 255, blue: 0xd4 / 255, alpha: 1) : NSColor(srgbRed: 0x8a / 255, green: 0x3a / 255, blue: 0x86 / 255, alpha: 1) },
      onAccent: NSColor(name: nil) { Brand.isDark($0) ? NSColor(srgbRed: 0x13 / 255, green: 0x20 / 255, blue: 0x19 / 255, alpha: 1) : NSColor(srgbRed: 0xee / 255, green: 0xf3 / 255, blue: 0xe7 / 255, alpha: 1) })
  }

  private static func isDark(_ appearance: NSAppearance) -> Bool {
    appearance.bestMatch(from: [.aqua, .darkAqua]) == .darkAqua
  }
}

/// A theme's accent, and what shows on a fill of it, for SwiftUI.
extension Brand.Theme {
  public var accentColor: Color { Color(nsColor: accent) }
  public var onAccentColor: Color { Color(nsColor: onAccent) }
}

/// The states, for SwiftUI. What succeeds is in a theme's accent.
extension ShapeStyle where Self == Color {
  public static var error: Color { Color(nsColor: Brand.Status.error) }
  public static var warning: Color { Color(nsColor: Brand.Status.warning) }
  public static var pending: Color { Color(nsColor: Brand.Status.pending) }
}
