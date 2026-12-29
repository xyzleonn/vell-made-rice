//@ pragma AppId rice-greeter
import Quickshell
import Quickshell.Io
import Quickshell.Services.Greetd
import Quickshell.Wayland
import Quickshell.Widgets
import QtQuick
import QtQuick.Effects

// Login screen, same look as the lock screen (scripts/apply-lock): black glass and white, only the password to type.
// Wallpaper and monitor layout are copies in /var/lib/rice-greeter that the "recolor" script keeps up to date.
ShellRoot {
    id: root
    readonly property string dir: Quickshell.env("RICE_GREETER_DIR") || "/var/lib/rice-greeter"
    property string user: s.user
    property string password: ""
    property string message: ""
    property bool failed: false
    property bool caps: false
    signal rejected()
    readonly property bool busy: Greetd.state !== GreetdState.Inactive
    readonly property string mainScreen: (Quickshell.screens.find(x => x.name === s.primary) ?? Quickshell.screens[0])?.name ?? ""

    function login() {
        if (busy || !user) return;
        failed = false;
        message = "";
        Greetd.createSession(user);
    }
    function reject(text) { password = ""; failed = true; message = text; rejected(); }

    FileView {
        path: root.dir + "/settings.json"; blockLoading: true; printErrors: false
        JsonAdapter {
            id: s
            property string user: ""
            property string primary: ""
            property bool clock24: true
            property int lockBlur: 2
            property int lockClockSize: 120
            property bool lockAvatar: true
            property string font: "Inter"
        }
    }
    Connections {
        target: Greetd
        function onAuthMessage(message, error, responseRequired, echoResponse) {
            if (responseRequired) Greetd.respond(root.password);
            else if (message) root.message = message;
        }
        function onAuthFailure(message) { root.reject("Wrong password. Try again."); }
        function onError(error) { root.reject("Login failed: " + error); }
        function onReadyToLaunch() {
            Greetd.launch(["start-hyprland"], ["XDG_SESSION_TYPE=wayland", "XDG_CURRENT_DESKTOP=Hyprland"]);
        }
    }
    Process {
        id: capsAsk
        running: true
        command: ["hyprctl", "devices", "-j"]
        stdout: StdioCollector { onStreamFinished: { try { root.caps = JSON.parse(text).keyboards.some(k => k.capsLock); } catch (e) { root.caps = false; } } }
    }
    SystemClock { id: clock; precision: SystemClock.Minutes }

    readonly property color white: "#f5f5f5"
    readonly property color glass: Qt.rgba(10 / 255, 10 / 255, 10 / 255, 0.72)
    readonly property color edge: Qt.rgba(245 / 255, 245 / 255, 245 / 255, 0.12)

    component Txt: Text {
        color: root.white
        font { family: s.font; pixelSize: 15; weight: Font.DemiBold }
        textFormat: Text.PlainText
    }
    // lights up under the pointer, asks once more before it does it
    component Power: Item {
        id: power
        property string label
        property var command
        property bool sure: false
        width: word.implicitWidth; height: 36
        Txt {
            id: word
            anchors.centerIn: parent
            text: power.sure ? "Sure?" : power.label
            font.pixelSize: 14
            opacity: area.containsMouse || power.sure ? 1 : 0.55
            Behavior on opacity { NumberAnimation { duration: 160 } }
        }
        Timer { id: calm; interval: 3000; onTriggered: power.sure = false }
        MouseArea {
            id: area
            anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor
            onClicked: if (power.sure) Quickshell.execDetached(power.command); else { power.sure = true; calm.restart(); }
        }
    }

    Variants {
        model: Quickshell.screens
        PanelWindow {
            id: win
            required property var modelData
            readonly property bool main: modelData.name === root.mainScreen
            screen: modelData
            anchors { top: true; bottom: true; left: true; right: true }
            exclusionMode: ExclusionMode.Ignore
            WlrLayershell.namespace: "rice-greeter"
            WlrLayershell.keyboardFocus: main ? WlrKeyboardFocus.Exclusive : WlrKeyboardFocus.None
            color: "#0a0a0a"

            Image {
                id: wallpaper
                anchors.fill: parent
                source: "file://" + root.dir + "/wallpaper"
                sourceSize: Qt.size(win.width, win.height)
                fillMode: Image.PreserveAspectCrop
                visible: false
            }
            Item {
                anchors { fill: parent; margins: -2 } // the effect leaves a thin line at the edge
                opacity: wallpaper.status === Image.Ready ? 1 : 0
                Behavior on opacity { NumberAnimation { duration: 400 } }
                MultiEffect {
                    anchors.fill: parent
                    source: wallpaper
                    autoPaddingEnabled: false
                    blurEnabled: s.lockBlur > 0; blur: Math.min(1, s.lockBlur / 3); blurMax: 64
                }
                Rectangle { anchors.fill: parent; color: Qt.rgba(0, 0, 0, 0.3) }
            }
            Column {
                anchors { horizontalCenter: parent.horizontalCenter; top: parent.top; topMargin: 90 }
                spacing: 4
                layer { enabled: true; effect: MultiEffect { shadowEnabled: true; shadowColor: "black"; shadowOpacity: 0.6; shadowBlur: 0.8; blurMax: 32; shadowVerticalOffset: 1 } }
                Txt { anchors.horizontalCenter: parent.horizontalCenter; text: Qt.locale("en_GB").toString(clock.date, "dddd, d MMMM"); font.pixelSize: 27; opacity: 0.9 }
                Txt {
                    anchors.horizontalCenter: parent.horizontalCenter
                    text: Qt.formatTime(clock.date, s.clock24 ? "HH:mm" : "h:mm")
                    font { pixelSize: Math.round(s.lockClockSize * 1.333); family: s.font === "Inter" ? "Inter Display" : s.font }
                    opacity: 0.92
                }
            }

            Loader {
                anchors.fill: parent
                active: win.main
                focus: true
                sourceComponent: FocusScope {
                    id: page
                    focus: true
                    property bool shown: false
                    Component.onCompleted: shown = true
                    Column {
                        id: card
                        anchors { horizontalCenter: parent.horizontalCenter; bottom: parent.bottom; bottomMargin: 80 }
                        spacing: 12
                        transform: Translate { id: push; y: page.shown ? 0 : 60; Behavior on y { SpringAnimation { spring: 4; damping: 0.28 } } }
                        opacity: page.shown ? 1 : 0
                        Behavior on opacity { NumberAnimation { duration: 300 } }
                        ClippingRectangle {
                            visible: s.lockAvatar
                            anchors.horizontalCenter: parent.horizontalCenter
                            width: 76; height: 76; radius: 38
                            color: "#141414"
                            Txt { anchors.centerIn: parent; visible: face.status !== Image.Ready; text: "󰣇"; font { family: "JetBrainsMono Nerd Font Propo"; pixelSize: 38 } }
                            Image { id: face; anchors.fill: parent; source: "file://" + root.dir + "/face"; sourceSize: Qt.size(152, 152); fillMode: Image.PreserveAspectCrop; visible: status === Image.Ready }
                        }
                        Txt { anchors.horizontalCenter: parent.horizontalCenter; visible: s.user !== ""; text: s.user; font.pixelSize: 17 }
                        // only when nobody is written down: then the name has to be typed
                        TextInput {
                            id: name
                            anchors.horizontalCenter: parent.horizontalCenter
                            visible: s.user === ""
                            width: 260; horizontalAlignment: TextInput.AlignHCenter
                            text: root.user
                            color: root.white
                            font { family: s.font; pixelSize: 17; weight: Font.DemiBold }
                            enabled: !root.busy
                            focus: s.user === ""
                            onTextEdited: root.user = text
                            onAccepted: field.forceActiveFocus()
                            KeyNavigation.tab: field
                            Txt { anchors.centerIn: parent; visible: parent.text === ""; text: "User name"; opacity: 0.6 }
                        }
                        Rectangle {
                            id: pill
                            anchors.horizontalCenter: parent.horizontalCenter
                            // grows a little once something is typed
                            width: field.length ? 290 : 260; height: 44; radius: 22
                            Behavior on width { SpringAnimation { spring: 5; damping: 0.3 } }
                            color: root.glass
                            border { width: 1; color: root.failed ? "#f87171" : root.busy ? Qt.alpha(root.white, 0.7) : root.edge }
                            Behavior on border.color { ColorAnimation { duration: 200 } }
                            TextInput {
                                id: field
                                anchors.fill: parent
                                opacity: 0 // the dots below stand for it
                                echoMode: TextInput.Password
                                enabled: !root.busy
                                focus: s.user !== ""
                                text: root.password
                                onTextChanged: { while (dots.count < length) dots.append({}); while (dots.count > length) dots.remove(dots.count - 1); }
                                onTextEdited: { root.password = text; root.failed = false; root.message = ""; }
                                onAccepted: root.login()
                                Keys.onReleased: e => { if (e.key === Qt.Key_CapsLock) capsAsk.running = true; }
                                // comes back after a wrong password
                                onEnabledChanged: if (enabled) forceActiveFocus()
                            }
                            Row {
                                anchors.centerIn: parent
                                spacing: 6
                                Repeater {
                                    model: ListModel { id: dots }
                                    delegate: Rectangle {
                                        width: 9; height: 9; radius: 4.5; color: root.white
                                        visible: index < 24
                                        NumberAnimation on scale { from: 0; to: 1; duration: 260; easing { type: Easing.OutBack; overshoot: 3 } }
                                    }
                                }
                            }
                            Txt { anchors.centerIn: parent; visible: !field.length; text: root.busy ? "Checking …" : root.failed ? "Wrong password" : "Enter Password"; font.pixelSize: 14; opacity: 0.85 }
                        }
                        Txt {
                            anchors.horizontalCenter: parent.horizontalCenter
                            height: 18
                            text: root.failed && !root.message.startsWith("Wrong") ? root.message : root.caps && !root.busy ? "Caps Lock is on" : ""
                            color: root.failed ? "#f87171" : "#fbbf24"
                            font.pixelSize: 13
                        }
                    }
                    SequentialAnimation {
                        id: shake
                        loops: 2
                        NumberAnimation { target: card; property: "anchors.horizontalCenterOffset"; to: 12; duration: 50 }
                        NumberAnimation { target: card; property: "anchors.horizontalCenterOffset"; to: -12; duration: 80 }
                        NumberAnimation { target: card; property: "anchors.horizontalCenterOffset"; to: 0; duration: 50 }
                    }
                    Connections { target: root; function onRejected() { shake.restart(); } }
                    Row {
                        anchors { right: parent.right; bottom: parent.bottom; margins: 28 }
                        spacing: 24
                        Power { label: "Reboot"; command: ["systemctl", "reboot"] }
                        Power { label: "Power off"; command: ["systemctl", "poweroff"] }
                    }
                }
            }
        }
    }
}
