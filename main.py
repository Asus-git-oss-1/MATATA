from telethon.sync import TelegramClient
from telethon.sessions import StringSession
from telethon.tl.functions.channels import InviteToChannelRequest
from telethon.errors import FloodWaitError, PeerFloodError, UserPrivacyRestrictedError, UserAlreadyParticipantError, UserNotMutualContactError
import asyncio
import random
import os

# === DATOS DE EJEMPLO (INVENTADOS) ===
api_id = int(os.environ["TG_API_ID"])
api_hash = os.environ["TG_API_HASH"]
session_str = os.environ["TG_SESSION"]

# ⚠️ CAMBIA ESTOS DOS DATOS POR LOS TUYOS:
# GRUPO DE ORIGEN: de donde se obtienen los datos
SOURCE_GROUP =   -1005654678589    #"@ o ID canal_origen"

# CANAL DE DESTINO: donde se procesará la información
TARGET_CHANNEL = -1004414628344    #"@ o ID canal_destino"

MAX_PER_RUN = 25

async def main():
    async with TelegramClient(StringSession(session_str), api_id, api_hash) as client:
        source = await client.get_entity(SOURCE_GROUP)
        target = await client.get_entity(TARGET_CHANNEL)

        members = await client.get_participants(source)
        print(f"Miembros encontrados en origen: {len(members)}")

        invited = 0
        for user in members:
            if invited >= MAX_PER_RUN:
                break

            try:
                await client(InviteToChannelRequest(channel=target, users=[user]))
                invited += 1
                print(f"[{invited}/{MAX_PER_RUN}] Agregado: {user.id}")
                await asyncio.sleep(random.randint(45, 120))
            except FloodWaitError as e:
                print(f"FloodWait: esperando {e.seconds} segundos...")
                await asyncio.sleep(e.seconds + 30)
            except PeerFloodError:
                print("PeerFlood detectado. Deteniendo por hoy.")
                break
            except (UserPrivacyRestrictedError, UserAlreadyParticipantError, UserNotMutualContactError):
                print(f"Saltando {user.id} (privacidad o ya está dentro)")
                continue
            except Exception as e:
                print(f"Error con {user.id}: {e}")
                continue

        print(f"Total agregados en esta ejecución: {invited}")

if __name__ == "__main__":
    asyncio.run(main())
