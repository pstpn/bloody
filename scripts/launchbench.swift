import CoreGraphics
import Foundation

// usage: launchbench <owner-substr> <cmd> [args...]
let args = CommandLine.arguments
if args.count < 3 { print("usage: launchbench owner cmd [args...]"); exit(2) }
let target = args[1].lowercased()
let proc = Process()
proc.executableURL = URL(fileURLWithPath: args[2])
proc.arguments = Array(args.dropFirst(3))
proc.standardOutput = FileHandle.nullDevice
proc.standardError = FileHandle.nullDevice
let t0 = Date()
do { try proc.run() } catch { print("spawn-failed \(error)"); exit(3) }
while Date().timeIntervalSince(t0) < 15.0 {
    let list = CGWindowListCopyWindowInfo([.optionOnScreenOnly, .excludeDesktopElements], kCGNullWindowID) as? [[String: Any]] ?? []
    for w in list {
        let owner = (w[kCGWindowOwnerName as String] as? String ?? "").lowercased()
        let on = w[kCGWindowIsOnscreen as String] as? Bool ?? false
        if on && owner.contains(target) {
            let ms = Int(Date().timeIntervalSince(t0) * 1000.0)
            let pid = proc.processIdentifier
            print("ok \(ms) \(pid) \(owner)")
            exit(0)
        }
    }
    usleep(1500)
}
print("timeout \(proc.processIdentifier)")
proc.terminate()
exit(1)
