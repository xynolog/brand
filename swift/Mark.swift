// Written by generate.py from src/mark.svg. Edit that and run generate.sh, not this file.
import AppKit

extension Brand {
  /// What the mark draws on its tile, without the tile or its colours, as a template image
  /// `side` points square: for a menu bar, which gives it the bar's own colour.
  public static func markTemplate(side: CGFloat) -> NSImage {
    let image = NSImage(size: NSSize(width: side, height: side), flipped: true) { frame in
      let transform = NSAffineTransform()
      transform.translateX(by: frame.minX, yBy: frame.minY)
      transform.scale(by: frame.width / 41)
      transform.translateX(by: -11.5, yBy: -11.5)
      transform.concat()
      NSColor.black.set()
      do {
        let line = NSBezierPath()
        line.move(to: NSPoint(x: 14, y: 28))
        line.line(to: NSPoint(x: 14, y: 14))
        line.line(to: NSPoint(x: 28, y: 14))
        line.move(to: NSPoint(x: 50, y: 36))
        line.line(to: NSPoint(x: 50, y: 50))
        line.line(to: NSPoint(x: 36, y: 50))
        line.lineWidth = 5
        line.lineCapStyle = .round
        line.lineJoinStyle = .round
        line.stroke()
      }
      NSBezierPath(ovalIn: NSRect(x: 25, y: 25, width: 14, height: 14)).fill()
      return true
    }
    image.isTemplate = true
    image.accessibilityDescription = "Xynolog"
    return image
  }
}
