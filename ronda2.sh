# Ronda 2 (21/12/2026): qwen3:1.7b, ventana de 40.960 tokens (la máxima del modelo), esperas de 2 h.
# Primero «Di hola» y las cinco tareas con Hermes; después lo mismo con OpenClaw. Se ejecuta como root dentro del contenedor.
cd /root; export HOME=/root PATH=/root/.local/bin:/root/.hermes/bin:/root/.npm-global/bin:$PATH
for AG in hermes openclaw; do
  t=$(date +%s)
  if [ $AG = hermes ]; then timeout 7500 hermes chat -q "Di hola" --oneshot -Q > hola-$AG.out 2>&1; else timeout 7500 openclaw agent exec "Di hola" > hola-$AG.out 2>&1; fi
  echo "$(date +%T) $AG hola $(($(date +%s)-t)) s salida $?"
  python3 tareas.py $AG 2
done
echo FIN
