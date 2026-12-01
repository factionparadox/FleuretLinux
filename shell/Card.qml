// SPDX-License-Identifier: GPL-3.0-or-later
// A panel with a gilt border and a carved piece in each corner.
import QtQuick

Rectangle {
    id: card
    property int corner: 56
    color: Theme.ground
    border { color: Theme.gold; width: 2 }

    Rectangle {
        anchors { fill: parent; margins: 6 }
        color: "transparent"
        border { color: Theme.goldDark; width: 1 }
        opacity: 0.6
    }
    Repeater {
        model: [[0, 0], [1, 0], [0, 1], [1, 1]]
        Image {
            required property var modelData
            x: modelData[0] ? card.width - width + 3 : -3
            y: modelData[1] ? card.height - height + 3 : -3
            width: card.corner
            height: card.corner
            source: Theme.art + "corner-gilt.png"
            sourceSize.width: 192
            mipmap: true
            transform: Scale {
                origin.x: card.corner / 2
                origin.y: card.corner / 2
                xScale: modelData[0] ? -1 : 1
                yScale: modelData[1] ? -1 : 1
            }
        }
    }
}
