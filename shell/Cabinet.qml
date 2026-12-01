// SPDX-License-Identifier: GPL-3.0-or-later
// A panel built like a piece of cabinet work: a gilt frame with carved
// corners (cut in nine, so it takes any size), a border of parquetry,
// two fillets of stringing, and the damask sunk inside, in the frame's
// shadow. A crest stands on the top edge unless `crest` is false.
// What you put in it lies on the damask; give the cabinet its size and
// read `inside` for the room there is.
import QtQuick

Item {
    id: root
    property bool crest: true
    default property alias content: field.data
    readonly property int head: crest ? 40 : 6         // room above the frame
    readonly property int rim: 34                      // frame + inlay, each side
    readonly property size inside: Qt.size(field.width, field.height)
    readonly property int chrome: head + 12 + 44        // height that is not field

    BorderImage {
        y: root.head - 12
        width: parent.width
        height: parent.height - root.head + 12
        border { left: 52; right: 52; top: 52; bottom: 52 }
        source: Theme.art + "plaque-" + Theme.name + ".png"
    }
    Image {
        x: 22
        y: root.head + 10
        width: parent.width - 44
        height: parent.height - root.head - 12 - 20
        fillMode: Image.Tile
        source: Theme.art + "tile-cubes-" + Theme.name + ".png"
    }
    Rectangle {
        x: field.x - 2; y: field.y - 2; width: field.width + 4; height: field.height + 4
        color: "transparent"
        border { color: Theme.boxwood; width: 1 }
    }
    Image {
        x: field.x; y: field.y; width: field.width; height: field.height
        fillMode: Image.Tile
        source: Theme.art + "tile-damas-" + Theme.name + ".png"
    }
    Shade { x: field.x; y: field.y; width: field.width; height: 10; strength: 0.4 }
    Shade { x: field.x; y: field.y; width: 9; height: field.height; from: "left"; strength: 0.32 }
    Rectangle { x: field.x; y: field.y; width: field.width; height: field.height; color: "transparent"; border { color: Theme.ebony; width: 1 } }
    Image {
        visible: root.crest
        anchors.horizontalCenter: parent.horizontalCenter
        y: root.head - 40
        width: 136
        height: 56
        source: Theme.art + "crest-" + Theme.name + ".png"
    }
    Item {
        id: field
        x: root.rim
        y: root.head + 22
        width: parent.width - 2 * root.rim
        height: parent.height - root.chrome
    }
}
