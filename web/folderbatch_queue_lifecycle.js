import { app } from "/scripts/app.js";
import { api } from "/scripts/api.js";
import { installQueueLifecycle } from "./modules/utils.js";

app.registerExtension({
    name: "AlexDS9.FolderBatch.QueueLifecycle",
    setup() {
        installQueueLifecycle(api);
    },
});
