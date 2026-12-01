import afterCall from "./functions/afterCall.ts";
import callMe from "./functions/callMe.ts";
import callMeRetell from "./functions/callMeRetell.ts";
import callStatus from "./functions/callStatus.ts";
import connections from "./functions/connections.ts";
import getContext from "./functions/getContext.ts";
import jarvisVoice from "./functions/jarvisVoice.ts";
import logActivity from "./functions/logActivity.ts";
import logSession from "./functions/logSession.ts";
import nativeCallHook from "./functions/nativeCallHook.ts";
import remember from "./functions/remember.ts";
import retellDiscover from "./functions/retellDiscover.ts";
import retellWebhook from "./functions/retellWebhook.ts";
import sendCheck from "./functions/sendCheck.ts";
import talkReply from "./functions/talkReply.ts";
import talkSend from "./functions/talkSend.ts";
import talkStart from "./functions/talkStart.ts";
import upsertLead from "./functions/upsertLead.ts";
import upsertProfile from "./functions/upsertProfile.ts";
import upsertTask from "./functions/upsertTask.ts";
const HANDLERS = { afterCall, callMe, callMeRetell, callStatus, connections, getContext, jarvisVoice, logActivity, logSession, nativeCallHook, remember, retellDiscover, retellWebhook, sendCheck, talkReply, talkSend, talkStart, upsertLead, upsertProfile, upsertTask };
export function getHandler(name) {
  return Object.prototype.hasOwnProperty.call(HANDLERS, name) ? HANDLERS[name] : null;
}
export const HANDLER_NAMES = Object.keys(HANDLERS);
