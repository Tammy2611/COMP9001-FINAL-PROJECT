import random
#========Station========
class Station:
    def __init__(self, name,level):
        self.name = name
        self.level = level
        self.waiting_passengers = 0

    def generate_passengers(self, event, express_mode):
        #---mega stations---
        if self.level == "mega":
            new_passengers = random.randint(20, 40)
        #---big stations---
        elif self.level == "big":
            new_passengers = random.randint(10, 25)
        #---other samll stations---
        else:
            new_passengers = random.randint(3, 9)

        #---raining day---
        if event == "rain":
            new_passengers += 10
        #---peak time---
        elif event =="peak":
            new_passengers += 20

        #---express train effect---
        if express_mode:
            #express helps big sattions
            if self.level in ["mega", "big"]:
                new_passengers -= 15
            if new_passengers < 0:
                new_passengers = 0
            #small stations become crowded
            else:
                new_passengers += 9

        self.waiting_passengers += new_passengers

    def board_passengers(self, capacity):
        boarded = min(self.waiting_passengers, capacity)
        self.waiting_passengers -= boarded
        return boarded

#========Train========
class Train:
    def __init__(self, capacity):
        self.capacity = capacity
        self.current_load = 0
        self.position = 0

    def move(self, stations):
        station = stations[self.position]
        print(f"\n🚆 Train Arrived at {station.name}")

    #off the train
        leaving = random.randint(0, self.current_load)
        self.current_load -= leaving
        print(f"⬇️👮🏻 {leaving} passengers left the train")

    #board the train
        space = self.capacity - self.current_load
        boarded = station.board_passengers(space)
        self.current_load += boarded
        print(f"⬆️👮🏻{boarded} passengers boarded")
        
        load_ratio = self.current_load / self.capacity
        bars = int(load_ratio * 20)
        bar = "█" * bars + "-" * (20 - bars)
        print(f"🚆 Train Load: [{bar}] {self.current_load}/{self.capacity}")

    #go on next station
        self.position = (self.position+1) % len(stations)
        return boarded

#========Predictor (fake AI)========
class Predictor:
    def predict(self, stations):
        predictions = {}
        for s in stations:
            if s.level == "mega":
                predicted = int(s.waiting_passengers * 1.5)
            elif s.level == "big":
                predicted = int(s.waiting_passengers * 1.3)    
            else:
                predicted = int(s.waiting_passengers * 1.1)
    
            predictions[s.name]=predicted
        return predictions

#========Game========
class Game:
    def __init__(self):
        self.stations = [
            Station("Central", "mega"),
            Station("Redfern", "mega"),

            Station("Wynyard", "big"),
            Station("Town Hall", "big"),
            Station("Newtown", "big"),

            Station("Macdonaldtown", "small"),
            Station("Stanmore", "small"),
            Station("Petersham", "small"),
            Station("Lewisham", "small"),
            Station("Summer Hill", "small"),
            Station("Ashfield", "small")
            ]
        self.train = Train(capacity = 100)
        self.predictor = Predictor()
        self.round = 0
        self.max_rounds = 5
        self.money = 500
        self.express_mode = False
        self.satisfaction = 100

    def random_event(self):
        event = random.choice(["Normal", "Rain", "Peak"])
        print(f"\n🔴 Today's Event: {event}")
        return event
    
    def emergency_event(self):
        trigger = random.randint(1, 100)
        #40% chance
        if trigger <= 30:
            print("\n🆘 EMERGENCY EVENT: Signal Failure!")
            choice = input("Fix Immediately for $200? (y/n): ")
            #Fix
            if choice.lower()=="y":
                if self.money >= 200:
                    self.money -= 200
                    print("🛠️ Problem fixed!")
                else:
                    for s in self.stations:
                        s.waiting_passengers += 20
                    
                    print("❌ Not enough money!")
                    print("🚨OMG Train delays caused Overcrowding!🚨")
            #ignore
            elif choice.lower()=="n":
                print("🚨OMG Train delays caused Overcrowding!🚨")
                for s in self.stations:
                    s.waiting_passengers += 20
            #all station increase passengers
            else:
                print("Invalid Input!!")
                for s in self.stations:
                    s.waiting_passengers += 20
                

    def play_round(self):
        
        print(f"\n======ROUND{self.round}======")
        print(f"\n💰 Current Money: {self.money}")
        #reset express every round
        self.express_mode = False

        event = self.random_event()
        self.emergency_event()
       

        #-----create passengers-----
        for s in self.stations:
            s.generate_passengers(event, self.express_mode)
        
        #-----show current condition-----
        print("\n" + "=" * 35)
        print("\n🧑 CURRENT WAITING PASSENGERS")
        for s in self.stations:
            print(f"{s.name:<15} | {s.waiting_passengers:>3} passengers")
        print("=" * 35)
    
        #-----predict-----
        prediction = self.predictor.predict(self.stations)
        print("\n🔮 Prediction (next demand): ")
        for station, demand in prediction.items():
            print(f"{station:<15} | {demand:>3} passengers")
    
         #-----Add Capacity (players decision making)-----
        choice = input("\n💺 Add +20 train capacity next round for $100? (y/n): ")
        if choice.lower() =="y":
            if self.money >= 100:
                self.train.capacity += 20
                self.money -= 100
                print("✅ Capacity increased!")
                print(f"💰 Remaining Money: {self.money}")
            else:
                print("❌ Not enough money!")


        #-----Express (players decision making)-----
        express = input("\n🚄 Activate Express Train next round for $150? (y/n): ")
        if express.lower() == "y":
            if self.money >= 150:
                self.express_mode = True
                self.money -= 150
                print("✅🚄 Express Train Activated!")
                print(f"💰 Remaining Money: {self.money}")
            else:
                print("❌ Not enough money!")
        else:
            self.express_mode = False

        #-----train moved-----
        boarded = self.train.move(self.stations)
        #satisfaction
        self.satisfaction += boarded*0.04
        if self.satisfaction > 100:
            self.satisfaction = 100
        #Money
        self.money += boarded * 2
        print(f"🤑 Earned: {boarded * 2}")

        #-----score-----
        self.update_satisfaction()
    def update_satisfaction(self):
        total_waiting = sum(s.waiting_passengers for s in self.stations)
        self.satisfaction -= total_waiting * 0.05
    
        print(f"\n🚉 Total waiting passengers: {total_waiting}")

        if self.satisfaction >= 80:
            mood = "😄 Super Happy!"
        elif self.satisfaction >= 50:
            mood = "🙂 Stable..."   
        else:
            mood = "😡 Angry, Ready giving bad review to the Station!"
        print(f"😊 Satisfaction: {self.satisfaction:.1f} ({mood})")

#========Run========
    def run(self):
        print("🚉Train Management Game Start!🕹️")
        while self.round < self.max_rounds:
            self.round+=1
            self.play_round()

            #Game over condition
            if self.satisfaction <= 0:
                print("\n💔 Passengers are so tired of waiting!!")
                print("🚫STATION SHUT DOWN DUE TO CUSTOMER COMPLAINTS🚫")
                break
    
        print()
        print("=====GAME OVER=====")
        print(f"🙂🚩final Satisfaction: {self.satisfaction:.1f}")

if __name__ == "__main__":
    game = Game()
    game.run()
    
