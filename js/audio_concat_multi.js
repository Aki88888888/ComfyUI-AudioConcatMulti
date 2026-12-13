import { app } from "/scripts/app.js";

const NODE_TYPE = "AudioConcatMulti";
const PREFIX = "audio_";
const SLOT_TYPE = "AUDIO";

function dynamicInputs(node) {
    if (!node.inputs) return;

    let slots = node.inputs.filter((input) => input.name?.startsWith(PREFIX));

    // Always keep at least the first slot.
    if (slots.length === 0) {
        node.addInput(`${PREFIX}1`, SLOT_TYPE);
        slots = node.inputs.filter((input) => input.name?.startsWith(PREFIX));
    }

    // If the last dynamic slot is connected, create one fresh empty slot.
    let last = slots[slots.length - 1];
    if (last && last.link != null) {
        const nextIndex = Math.max(
            ...slots.map((input) => {
                const n = parseInt(input.name.substring(PREFIX.length), 10);
                return Number.isFinite(n) ? n : 0;
            })
        ) + 1;

        node.addInput(`${PREFIX}${nextIndex}`, SLOT_TYPE);
    }

    // Remove redundant empty slots at the end, but always leave exactly
    // one empty trailing slot. Connected slots in the middle are untouched.
    while (true) {
        slots = node.inputs.filter((input) => input.name?.startsWith(PREFIX));
        if (slots.length <= 1) break;

        const lastSlot = slots[slots.length - 1];
        const previousSlot = slots[slots.length - 2];

        if (lastSlot.link == null && previousSlot.link == null) {
            node.removeInput(node.inputs.indexOf(lastSlot));
        } else {
            break;
        }
    }
}

app.registerExtension({
    name: "OpenAI.AudioConcatMulti.DynamicInputs",

    async nodeCreated(node) {
        if (node.constructor.type !== NODE_TYPE) return;

        const originalOnConnectionsChange = node.onConnectionsChange;

        node.onConnectionsChange = function () {
            const result = originalOnConnectionsChange?.apply(this, arguments);
            dynamicInputs(this);
            return result;
        };

        // Let workflow restoration finish, then normalize the trailing input.
        setTimeout(() => dynamicInputs(node), 0);
    },
});
