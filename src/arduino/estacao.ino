#define MODO_SIMULACAO 1

#if !MODO_SIMULACAO
#include "DHT.h"
#define DHTPIN 2
#define DHTTYPE DHT11
DHT dht(DHTPIN, DHTTYPE);
#endif

void setup() {
  Serial.begin(9600);
  randomSeed(analogRead(A0));

#if !MODO_SIMULACAO
  dht.begin();
#endif
}

void loop() {
  float temperatura;
  float umidade;
  float pressao = 1013.2 + random(-40, 40) / 10.0;

#if MODO_SIMULACAO
  temperatura = 22.0 + random(0, 90) / 10.0;
  umidade = 50.0 + random(0, 350) / 10.0;
#else
  temperatura = dht.readTemperature();
  umidade = dht.readHumidity();
#endif

  if (!isnan(temperatura) && !isnan(umidade)) {
    Serial.print("{");
    Serial.print("\"temperatura\":");
    Serial.print(temperatura);
    Serial.print(",\"umidade\":");
    Serial.print(umidade);
    Serial.print(",\"pressao\":");
    Serial.print(pressao);
    Serial.print(",\"localizacao\":\"Laboratorio de Automacao\"");
    Serial.print(",\"fonte\":\"arduino\"");
    Serial.println("}");
  }

  delay(5000);
}
