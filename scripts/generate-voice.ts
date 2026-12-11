import fs from "node:fs";
import path from "node:path";

const ELEVENLABS_API_KEY = process.env.ELEVENLABS_API_KEY;
const VOICE_ID = process.env.ELEVENLABS_VOICE_ID || "5wMG0piDBIrIFrjoxI4t";
const MODEL_ID = "eleven_multilingual_v2";

const DEFAULT_SCRIPT =
  "¿Crees que en el casino todo es suerte? La matemática decidió antes de que tocaras la mesa. Ese cinco punto dos por ciento de ventaja de la casa destruye cualquier racha a largo plazo. Domina las probabilidades... no las apuestes.";

async function main() {
  if (!ELEVENLABS_API_KEY) {
    console.error("Falta ELEVENLABS_API_KEY en el entorno.");
    process.exit(1);
  }

  const text = process.argv.slice(2).join(" ") || DEFAULT_SCRIPT;
  const outPath = path.resolve(process.cwd(), "public/audio/voice.mp3");
  fs.mkdirSync(path.dirname(outPath), { recursive: true });

  const url = `https://api.elevenlabs.io/v1/text-to-speech/${encodeURIComponent(
    VOICE_ID
  )}?output_format=mp3_44100_128`;

  const res = await fetch(url, {
    method: "POST",
    headers: {
      "xi-api-key": ELEVENLABS_API_KEY,
      "Content-Type": "application/json",
      Accept: "audio/mpeg",
    },
    body: JSON.stringify({
      text,
      model_id: MODEL_ID,
      language_code: "es",
      voice_settings: {
        stability: 0.48,
        similarity_boost: 0.8,
        style: 0.35,
        use_speaker_boost: true,
      },
    }),
  });

  if (!res.ok) {
    throw new Error(`ElevenLabs HTTP ${res.status}: ${await res.text()}`);
  }

  const buf = Buffer.from(await res.arrayBuffer());
  fs.writeFileSync(outPath, buf);
  console.log(`Voz generada en ${outPath} (${buf.length} bytes)`);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
