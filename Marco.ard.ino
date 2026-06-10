// Macro Controller - Button State Machine
// Uses INPUT_PULLUP on pin 2 (active LOW)

const int BUTTON_PIN = 2;
const unsigned long DEBOUNCE_DELAY = 50;      // Debounce time in ms
const unsigned long LONG_PRESS_TIME = 1000;   // 1 second for long press
const unsigned long DOUBLE_CLICK_TIME = 300;  // Max time between clicks for double-click

enum ButtonState {
  IDLE,
  PRESSED_WAIT,
  RELEASED_WAIT,
  LONG_PRESS_CONFIRMED
};

ButtonState currentState = IDLE;
unsigned long pressStartTime = 0;
unsigned long lastDebounceTime = 0;
int lastButtonReading = HIGH;
int stableButtonReading = HIGH;
int clickCount = 0;
unsigned long lastClickTime = 0;
bool eventSent = false;

void setup() {
  Serial.begin(9600);
  pinMode(BUTTON_PIN, INPUT_PULLUP);
}

void loop() {
  // Read button with debouncing
  int currentReading = digitalRead(BUTTON_PIN);
  
  if (currentReading != lastButtonReading) {
    lastDebounceTime = millis();
  }
  
  if ((millis() - lastDebounceTime) > DEBOUNCE_DELAY) {
    stableButtonReading = currentReading;
  }
  
  lastButtonReading = currentReading;
  
  // State machine for gesture detection
  switch (currentState) {
    case IDLE:
      if (stableButtonReading == LOW) {  // Button pressed
        currentState = PRESSED_WAIT;
        pressStartTime = millis();
        eventSent = false;
      }
      break;
      
    case PRESSED_WAIT:
      if (stableButtonReading == HIGH) {  // Released during press
        unsigned long pressDuration = millis() - pressStartTime;
        
        if (pressDuration < LONG_PRESS_TIME) {
          // Short press detected
          clickCount++;
          lastClickTime = millis();
          currentState = RELEASED_WAIT;
        } else {
          currentState = IDLE;
        }
      } else if (!eventSent && (millis() - pressStartTime) >= LONG_PRESS_TIME) {
        // Long press confirmed
        Serial.println("LONG");
        eventSent = true;
        currentState = LONG_PRESS_CONFIRMED;
      }
      break;
      
    case RELEASED_WAIT:
      // Wait for possible second click or timeout
      if (stableButtonReading == LOW) {
        // Another click detected
        currentState = PRESSED_WAIT;
        pressStartTime = millis();
      } else if ((millis() - lastClickTime) >= DOUBLE_CLICK_TIME) {
        // Timeout - send appropriate event
        if (clickCount == 1) {
          Serial.println("SINGLE");
        } else if (clickCount >= 2) {
          Serial.println("DOUBLE");
        }
        clickCount = 0;
        currentState = IDLE;
      }
      break;
      
    case LONG_PRESS_CONFIRMED:
      if (stableButtonReading == HIGH) {
        currentState = IDLE;
      }
      break;
  }
}
