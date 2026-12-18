// This show has no ticker. What comes from the server here is the count of answers from the chat.
import { LIVE } from './show.js'
export const ticker = () => {}, tickerReset = () => { LIVE.game = null }, feedTicker = d => { LIVE.game = d.game || null; LIVE.chat = d.chat }
