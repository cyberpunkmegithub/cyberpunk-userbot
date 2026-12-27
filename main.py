import os, time, asyncio, threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from telethon import TelegramClient, events
from telethon.sessions import StringSession

API_ID=int(os.environ["API_ID"]); API_HASH=os.environ["API_HASH"]; SESSION=os.environ["SESSION"]
START=time.time(); AFK={"on":False,"reason":""}

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200); self.end_headers(); self.wfile.write(b"OK")
    def log_message(self,*a): pass
threading.Thread(target=lambda: HTTPServer(("0.0.0.0",int(os.environ.get("PORT",10000))),H).serve_forever(),daemon=True).start()

client=TelegramClient(StringSession(SESSION),API_ID,API_HASH)

def uptime():
    s=int(time.time()-START); return f"{s//3600}h {(s%3600)//60}m {s%60}s"

@client.on(events.NewMessage(outgoing=True,pattern=r"^\.(alive|ping)$"))
async def alive(e):
    t=time.time(); m=await e.edit("🏓 Pong!"); ms=(time.time()-t)*1000
    await m.edit(f"""⬛⬛⬛⬛⬛⬛⬛⬛⬛
⬛📶📶📶📶📶📶📶⬛
⬛⬛⬛⬛📶⬛⬛📶⬛
⬛⬛⬛⬛📶⬛⬛📶⬛
⬛⬛⬛⬛📶⬛⬛📶⬛
⬛⬛⬛⬛⬛📶📶⬛⬛
⬛⬛⬛⬛⬛⬛⬛⬛⬛
⬛⬛📶📶📶📶📶⬛⬛
⬛📶⬛⬛⬛⬛⬛📶⬛
⬛📶⬛⬛⬛⬛⬛📶⬛
⬛📶⬛⬛⬛⬛⬛📶⬛
⬛⬛📶📶📶📶📶⬛⬛
⬛⬛⬛⬛⬛⬛⬛⬛⬛
⬛📶📶📶📶📶📶📶⬛
⬛⬛⬛⬛⬛⬛📶⬛⬛
⬛⬛⬛⬛⬛📶⬛⬛⬛
⬛⬛⬛⬛📶⬛⬛⬛⬛
⬛📶📶📶📶📶📶📶⬛
⬛⬛⬛⬛⬛⬛⬛⬛⬛
⬛⬛📶📶📶📶📶⬛⬛
⬛📶⬛⬛⬛⬛⬛📶⬛
⬛📶⬛⬛⬛⬛⬛📶⬛
⬛📶⬛📶⬛⬛⬛📶⬛
⬛⬛📶📶⬛⬛📶⬛⬛
⬛⬛⬛⬛⬛⬛⬛⬛⬛
⬛📶⬛📶📶📶📶📶⬛
⬛⬛⬛⬛⬛⬛⬛⬛⬛\n \n 🇵 🇮 🇳 🇬  : {ms:.4f} ms""")

@client.on(events.NewMessage(outgoing=True,pattern=r"^\.help$"))
async def help_cmd(e):
    await e.edit("⚡ **CyberPunk Userbot**\n`.alive` `.ping` `.id` `.info` (reply) `.stats`\n`.purge <n>` delete my msgs · `.dedupe` all / `.dedupe <n>`\n`.afk <reason>` `.back` `.tagall <msg>` `.echo <text>` `.del`\n`.calc 2+2` `.wiki Kerala` `.currency 100 AED INR`\n`.qr text` `.tr ml hello` `.weather Dubai` `.time`\n`.joke` `.quote` `.remind 10m call` `.note name text` `.get name`\n`.spam <n> text` `.repeat <n>` (reply) `.ghost text` `.type text`\n`.admins` `.members` `.block/.unblock` (reply) `.floodwait`\n`.ban/.kick/.mute/.unmute/.pin/.unpin` (reply, admin)\n`.welcome <text {mention}>` `.welcome off`")

@client.on(events.NewMessage(outgoing=True,pattern=r"^\.id$"))
async def id_cmd(e):
    r=await e.get_reply_message()
    await e.edit(f"🆔 Chat: `{e.chat_id}`" + (f"\n👤 User: `{r.sender_id}`" if r else ""))

@client.on(events.NewMessage(outgoing=True,pattern=r"^\.info$"))
async def info_cmd(e):
    r=await e.get_reply_message()
    if not r: return await e.edit("Reply to a user with `.info`")
    u=await r.get_sender()
    await e.edit(f"👤 **{getattr(u,'first_name','')} {getattr(u,'last_name','') or ''}**\n🆔 `{u.id}`\n🔗 @{getattr(u,'username',None) or 'none'}\n🤖 Bot: {getattr(u,'bot',False)}")

@client.on(events.NewMessage(outgoing=True,pattern=r"^\.purge(?: (\d+))?$"))
async def purge(e):
    n=min(int(e.pattern_match.group(1) or 10),100); me=await client.get_me(); ids=[]
    async for m in client.iter_messages(e.chat_id,limit=200):
        if m.sender_id==me.id and m.id!=e.id: ids.append(m.id)
        if len(ids)>=n: break
    await client.delete_messages(e.chat_id,ids); await e.edit(f"🧹 Purged {len(ids)} messages.")
    await asyncio.sleep(3); await e.delete()

@client.on(events.NewMessage(outgoing=True,pattern=r"^\.afk(?: (.*))?$"))
async def afk(e):
    AFK["on"]=True; AFK["reason"]=e.pattern_match.group(1) or "busy"
    await e.edit(f"💤 AFK: {AFK['reason']}")

@client.on(events.NewMessage(outgoing=True,pattern=r"^\.back$"))
async def back(e):
    AFK["on"]=False; await e.edit("✅ Back online!")

@client.on(events.NewMessage(incoming=True))
async def afk_reply(e):
    if AFK["on"] and e.is_private and not (await e.get_sender()).bot:
        await e.reply(f"💤 I'm AFK right now: {AFK['reason']}")

@client.on(events.NewMessage(outgoing=True,pattern=r"^\.tagall(?: (.*))?$"))
async def tagall(e):
    if not e.is_group: return await e.edit("Groups only.")
    msg=e.pattern_match.group(1) or "👋"; tags=[]
    async for u in client.iter_participants(e.chat_id):
        if not u.bot: tags.append(f"[{u.first_name}](tg://user?id={u.id})")
        if len(tags)>=5:
            await client.send_message(e.chat_id,msg+"\n"+" ".join(tags)); tags=[]; await asyncio.sleep(2)
    if tags: await client.send_message(e.chat_id,msg+"\n"+" ".join(tags))
    await e.delete()

@client.on(events.NewMessage(outgoing=True,pattern=r"(?s)^\.echo (.*)$"))
async def echo(e): await e.edit(e.pattern_match.group(1))

@client.on(events.NewMessage(outgoing=True,pattern=r"^\.del$"))
async def del_cmd(e):
    r=await e.get_reply_message()
    if r: await r.delete()
    await e.delete()

@client.on(events.NewMessage(outgoing=True,pattern=r"^\.(stats|uptime)$"))
async def stats(e): await e.edit(f"📊 Uptime: `{uptime()}`\n⚡ CyberPunk Userbot · Railway")

import urllib.request, urllib.parse, json, ast, operator
NOTES={}
def get_json(url):
    with urllib.request.urlopen(url,timeout=15) as r: return json.loads(r.read())

@client.on(events.NewMessage(outgoing=True,pattern=r"^\.calc (.+)$"))
async def calc(e):
    expr=e.pattern_match.group(1)
    try:
        tree=ast.parse(expr,mode="eval"); ops={ast.Add:operator.add,ast.Sub:operator.sub,ast.Mult:operator.mul,ast.Div:operator.truediv,ast.Pow:operator.pow,ast.Mod:operator.mod}
        def ev(n):
            if isinstance(n,ast.Expression): return ev(n.body)
            if isinstance(n,ast.Constant): return n.value
            if isinstance(n,ast.BinOp): return ops[type(n.op)](ev(n.left),ev(n.right))
            if isinstance(n,ast.UnaryOp): return -ev(n.operand)
            raise ValueError
        await e.edit(f"🧮 `{expr}` = **{ev(tree)}**")
    except Exception: await e.edit("❌ Bad expression")

@client.on(events.NewMessage(outgoing=True,pattern=r"^\.wiki (.+)$"))
async def wiki(e):
    q=urllib.parse.quote(e.pattern_match.group(1))
    try:
        d=get_json(f"https://en.wikipedia.org/api/rest_v1/page/summary/{q}")
        await e.edit(f"📚 **{d.get('title')}**\n{d.get('extract','')[:900]}")
    except Exception: await e.edit("❌ Not found")

@client.on(events.NewMessage(outgoing=True,pattern=r"^\.currency ([0-9.]+) ([A-Za-z]{3}) ([A-Za-z]{3})$"))
async def currency(e):
    amt,frm,to=float(e.pattern_match.group(1)),e.pattern_match.group(2).upper(),e.pattern_match.group(3).upper()
    try:
        d=get_json(f"https://open.er-api.com/v6/latest/{frm}"); rate=d["rates"][to]
        await e.edit(f"💱 {amt} {frm} = **{amt*rate:.2f} {to}**")
    except Exception: await e.edit("❌ Currency error. Example: `.currency 100 AED INR`")

@client.on(events.NewMessage(outgoing=True,pattern=r"^\.qr (.+)$"))
async def qr(e):
    url="https://api.qrserver.com/v1/create-qr-code/?size=600x600&data="+urllib.parse.quote(e.pattern_match.group(1))
    await client.send_file(e.chat_id,url,caption="📷 QR"); await e.delete()

@client.on(events.NewMessage(outgoing=True,pattern=r"(?s)^\.tr ([a-z]{2}) (.+)$"))
async def tr(e):
    lang,text=e.pattern_match.group(1),e.pattern_match.group(2)
    try:
        url="https://translate.googleapis.com/translate_a/single?client=gtx&sl=auto&tl="+lang+"&dt=t&q="+urllib.parse.quote(text)
        d=get_json(url); out="".join(x[0] for x in d[0])
        await e.edit(f"🌐 {out}")
    except Exception: await e.edit("❌ Translate failed")

@client.on(events.NewMessage(outgoing=True,pattern=r"^\.remind (\d+)([smh]) (.+)$"))
async def remind(e):
    n,unit,msg=int(e.pattern_match.group(1)),e.pattern_match.group(2),e.pattern_match.group(3)
    secs=n*{"s":1,"m":60,"h":3600}[unit]
    await e.edit(f"⏰ Reminder in {n}{unit}: {msg}")
    await asyncio.sleep(secs); await client.send_message("me",f"⏰ Reminder: {msg}")

@client.on(events.NewMessage(outgoing=True,pattern=r"(?s)^\.note (\S+) (.+)$"))
async def note_save(e):
    NOTES[e.pattern_match.group(1)]=e.pattern_match.group(2); await e.edit(f"📝 Saved note `{e.pattern_match.group(1)}`")

@client.on(events.NewMessage(outgoing=True,pattern=r"^\.get (\S+)$"))
async def note_get(e):
    await e.edit(NOTES.get(e.pattern_match.group(1),"❌ No such note"))

@client.on(events.NewMessage(outgoing=True,pattern=r"^\.(ban|kick|mute|unmute)$"))
async def admin_act(e):
    r=await e.get_reply_message()
    if not r: return await e.edit("Reply to user.")
    act=e.pattern_match.group(1)
    try:
        if act=="ban": await client.edit_permissions(e.chat_id,r.sender_id,view_messages=False)
        elif act=="kick": await client.kick_participant(e.chat_id,r.sender_id)
        elif act=="mute": await client.edit_permissions(e.chat_id,r.sender_id,send_messages=False)
        else: await client.edit_permissions(e.chat_id,r.sender_id,send_messages=True)
        await e.edit(f"✅ {act} done")
    except Exception as ex: await e.edit(f"❌ {ex}")

@client.on(events.NewMessage(outgoing=True,pattern=r"^\.(pin|unpin)$"))
async def pin_cmd(e):
    r=await e.get_reply_message()
    if not r: return await e.edit("Reply to message.")
    try:
        if e.pattern_match.group(1)=="pin": await client.pin_message(e.chat_id,r.id)
        else: await client.unpin_message(e.chat_id,r.id)
        await e.edit("📌 Done")
    except Exception as ex: await e.edit(f"❌ {ex}")

@client.on(events.NewMessage(outgoing=True,pattern=r"^\.dedupe(?: (\d+))?$"))
async def dedupe(e):
    n=int(e.pattern_match.group(1) or 0) or None
    await e.edit(f"🔍 Scanning {n or 'all'} messages for duplicates...")
    seen={}; dup=[]
    async for m in client.iter_messages(e.chat_id,limit=n):
        if m.id==e.id: continue
        if m.media and getattr(m.file,"size",None):
            key=("file",m.file.name,m.file.size)
        elif m.text:
            key=("text",m.sender_id,m.text.strip().lower())
        else:
            continue
        if key in seen: dup.append(m.id)
        else: seen[key]=m.id
    for i in range(0,len(dup),100):
        await client.delete_messages(e.chat_id,dup[i:i+100])
    await e.edit(f"🧹 Duplicate purge done: deleted **{len(dup)}** duplicates, kept first copy.")

WELCOME={}
@client.on(events.NewMessage(outgoing=True,pattern=r"(?s)^\.welcome(?: (.*))?$"))
async def welcome_cmd(e):
    arg=(e.pattern_match.group(1) or "").strip()
    if arg.lower()=="off":
        WELCOME.pop(e.chat_id,None); return await e.edit("👋 Welcome OFF")
    text=(arg[3:].strip() if arg.lower().startswith("dm ") else arg) or "👋 Welcome {mention} to **{group}**!\nGlad you joined us 🎉"
    WELCOME[e.chat_id]=(text,arg.lower().startswith("dm "))
    await e.edit("✅ Welcome ON\nUse {mention} {name} {username} {group}\n`.welcome off` to disable")

@client.on(events.ChatAction)
async def welcome_join(e):
    if not (e.user_joined or e.user_added): return
    cfg=WELCOME.get(e.chat_id)
    if not cfg: return
    text,dm_mode=cfg if isinstance(cfg,tuple) else (cfg,False)
    try:
        user=await e.get_user(); chat=await e.get_chat()
        mention=f"[{user.first_name}](tg://user?id={user.id})"
        msg=text.replace("{mention}",mention).replace("{name}",user.first_name or "").replace("{username}",("@"+user.username) if user.username else mention).replace("{group}",getattr(chat,"title","group"))
        await client.send_message(user.id if dm_mode else e.chat_id,msg)
    except Exception: pass

@client.on(events.NewMessage(outgoing=True,pattern=r"^\.weather (.+)$"))
async def weather_cmd(e):
    import urllib.request,json
    q=e.pattern_match.group(1)
    try:
        import urllib.parse as _p
        d=json.load(urllib.request.urlopen(f"https://wttr.in/{_p.quote(q)}?format=j1",timeout=10))
        c=d["current_condition"][0]
        await e.edit(f"🌤 **{q}** {c['temp_C']}°C, {c['weatherDesc'][0]['value']}, humidity {c['humidity']}%")
    except Exception: await e.edit("Weather kittiyilla")
@client.on(events.NewMessage(outgoing=True,pattern=r"^\.time$"))
async def time_cmd(e):
    import datetime
    dubai=datetime.timezone(datetime.timedelta(hours=4))
    await e.edit("🕒 "+datetime.datetime.now(dubai).strftime("%d %b %Y, %I:%M %p")+" Dubai")
@client.on(events.NewMessage(outgoing=True,pattern=r"^\.joke$"))
async def joke_cmd(e):
    import urllib.request,json
    try:
        d=json.load(urllib.request.urlopen("https://official-joke-api.appspot.com/random_joke",timeout=10))
        await e.edit(f"😂 {d['setup']}\n{d['punchline']}")
    except Exception: await e.edit("Joke kittiyilla")
@client.on(events.NewMessage(outgoing=True,pattern=r"^\.quote$"))
async def quote_cmd(e):
    import urllib.request,json
    try:
        d=json.load(urllib.request.urlopen("https://dummyjson.com/quotes/random",timeout=10))
        await e.edit(f"💬 {d['quote']}\n— {d['author']}")
    except Exception: await e.edit("Quote kittiyilla")

@client.on(events.NewMessage(outgoing=True,pattern=r"^\.spam (\d+) (.+)$"))
async def spam_cmd(e):
    n=min(int(e.pattern_match.group(1)),20); t=e.pattern_match.group(2)
    await e.delete()
    for _ in range(n): await client.send_message(e.chat_id,t)
@client.on(events.NewMessage(outgoing=True,pattern=r"^\.repeat (\d+)$"))
async def repeat_cmd(e):
    r=await e.get_reply_message()
    if not r: return await e.edit("Reply cheyyu")
    n=min(int(e.pattern_match.group(1)),20); await e.delete()
    for _ in range(n): await client.send_message(e.chat_id,r)
@client.on(events.NewMessage(outgoing=True,pattern=r"^\.ghost (.+)$"))
async def ghost_cmd(e):
    await e.delete(); m=await client.send_message(e.chat_id,e.pattern_match.group(1))
    import asyncio as a; await a.sleep(5); await m.delete()
@client.on(events.NewMessage(outgoing=True,pattern=r"^\.type (.+)$"))
async def type_cmd(e):
    t=e.pattern_match.group(1); cur=""
    for ch in t:
        cur+=ch; await e.edit(cur+"▌")
        import asyncio as a; await a.sleep(0.05)
    await e.edit(t)
@client.on(events.NewMessage(outgoing=True,pattern=r"^\.floodwait$"))
async def fw_cmd(e): await e.edit("✅ No floodwait")

@client.on(events.NewMessage(outgoing=True,pattern=r"^\.(block|unblock)$"))
async def block_cmd(e):
    r=await e.get_reply_message()
    if not r: return await e.edit("Reply cheyyu")
    from telethon.tl.functions.contacts import BlockRequest,UnblockRequest
    await client((BlockRequest if "un" not in e.text else UnblockRequest)(id=r.sender_id))
    await e.edit("✅ Done")
@client.on(events.NewMessage(outgoing=True,pattern=r"^\.admins$"))
async def admins_cmd(e):
    from telethon.tl.types import ChannelParticipantsAdmins
    a=[f"• {u.first_name}" async for u in client.iter_participants(e.chat_id,filter=ChannelParticipantsAdmins)]
    await e.edit("👑 Admins\n"+chr(10).join(a[:30]))
@client.on(events.NewMessage(outgoing=True,pattern=r"^\.members$"))
async def members_cmd(e):
    c=await client.get_participants(e.chat_id,limit=0)
    await e.edit(f"👥 Members: {c.total}")

async def main():
    # Railway may briefly run the old and new containers together on a
    # redeploy. Connecting the same Telethon session from both at once
    # invalidates it (AuthKeyDuplicatedError), so let the old one die first.
    await asyncio.sleep(45)
    from telethon.errors import AuthKeyDuplicatedError
    try:
        await client.start()
    except AuthKeyDuplicatedError:
        print("Session invalidated (used from two IPs). Paste a fresh SESSION in Railway; idling instead of crash-looping.",flush=True)
        await asyncio.sleep(3600)
        return
    bt=os.environ.get("BOT_TOKEN","").strip()
    if bt:
        bot=TelegramClient("assistant",API_ID,API_HASH)
        owner=(await client.get_me()).id
        relay={}
        @bot.on(events.NewMessage(incoming=True,func=lambda e:e.is_private))
        async def dm_relay(e):
            if e.sender_id==owner:
                r=await e.get_reply_message()
                if r and r.id in relay:
                    await bot.send_message(relay[r.id],e.text or "",file=e.media)
                    await e.reply("✅ Sent")
                elif e.text not in ("/start","/help"):
                    await e.reply("Reply to a forwarded DM to answer that person.")
                else:
                    await e.reply("⚡ **CyberPunk Assistant**\nDM relay on. Reply to forwarded messages to answer.")
                return
            u=await e.get_sender()
            name=f"{getattr(u,'first_name','')} {getattr(u,'last_name','') or ''}".strip()
            header=f"📩 **New DM**\n👤 {name} (@{getattr(u,'username',None) or 'none'})\n🆔 `{e.sender_id}`\n↩️ Reply to this message to answer\n\n{e.text or ''}"
            if e.text in ("/start","/help"):
                await e.reply(f"👋 Hey {name}\n\nWait for my master to come and see you to say hello!\n\nDon't spam until you will get report+block")
            m=await bot.send_message(owner,header,file=e.media)
            relay[m.id]=e.sender_id
        await bot.start(bot_token=bt)
    me=await client.get_me()
    print(f"Userbot started as {me.first_name} @{me.username}",flush=True)
    await client.run_until_disconnected()
asyncio.run(main())
