// Written by generate.py from src/mark.svg. Edit the mark and run generate.sh, not this file.
import AppKit

/// The mark's colours: its edge gradient runs from cyan to blue, on an ink tile.
public enum Brand {
  public static let blue = NSColor(srgbRed: 0x26 / 255, green: 0x76 / 255, blue: 0xff / 255, alpha: 1)
  public static let cyan = NSColor(srgbRed: 0x19 / 255, green: 0xe6 / 255, blue: 0xf2 / 255, alpha: 1)
  public static let ink = NSColor(srgbRed: 0x08 / 255, green: 0x0d / 255, blue: 0x19 / 255, alpha: 1)
}
