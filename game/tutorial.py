#så min vision är olika små tutorial banor för att lära ut olika saker
#så en bana för basic movement, en för enemies, en för nycklar & dörrar ex
# jag gör tutorial texten på engelska för jag antar att allt ska vara på engelska sen?

#tutorial steps är alla messages och steps delat upp i vilken tutorial map som körs

#de kan vänta på en action och då kan man inte göra nån annan action
#men lyckades int få det att funka att den väntar på att man är på en specifik tile

TUTORIAL_STEPS = {
    "tutorial1.txt":[
    {
        "message": "This is the start of the tutorial. Press UP arrow to add a forward move to your sequence queue!",
        "wait_for": "forward",
        "hint": "UP arrow = Move forward"

    },

    {
        "message": "Great! FORWARD is now the first step of your movement sequence. Press LEFT arrow to turn left!",
        "wait_for": "turn_left",
        "hint": "LEFT arrow = Turn left"

    },    
    {
        "message": "As you might see from the layout, you now need to move forward and then right!",
        "wait_for": "forward",
        "hint": "UP arrow = move forward"
    },

    {
        "message": "Great! now turn right. If anything goes wrong, you can delete moves with BACKSPACE!",
        "wait_for": "turn_right",
        "hint": "LEFT arrow = turn right"
    },
    {
        "message": "Great! Now press UP again to move forward.",
        "wait_for": "forward",
        "hint": "UP arrow = move forward"
    },
    {
        "message": "Great! Let's see how far we get. Now press R to run your sequence.",
        "wait_for": "run",
        "hint": "R = run sequence"

    },

    {
        "message": "Great! As you can see, we need to add a few more FORWARD movements to get to the end of the tunnel.",
        "wait_for": "forward",
        "hint": "UP = forward, R = run sequence"

    },
    {
        "message": "Great! As you can see, we need to add a few more FORWARD movements to get to the end of the tunnel.",
        "wait_for": "forward",
        "hint": "UP = forward, R = run sequence"

    },
    {
        "message": "Great! As you can see, we need to add a few more FORWARD movements to get to the end of the tunnel.",
        "wait_for": "forward",
        "hint": "UP = forward, R = run sequence"

    },
    {
        "message": "Great! As you can see, we need to add a few more FORWARD movements to get to the end of the tunnel.",
        "wait_for": "forward",
        "hint": "UP = forward, R = run sequence"

    },
    {
        "message": "Great! As you can see, we need to add a few more FORWARD movements to get to the end of the tunnel.",
        "wait_for": "run",
        "hint": "R = run sequence"

    },


],
    "tutorial2.txt": [
        {
            "message": "Repeating commands is inefficient. Loops solve this! Press L to start a loop! Then try to press K a few times to make the loop repeat 7 times.",
            "wait_for": "loop_open",
            "hint": "L = Start loop, K = increase loop count"
        },

        {
            "message": "Try to make loop count = 7. K = increase, L = confirm!",
            "wait_for": "loop_confirm",
            "hint": "K = increase, L = confirm",
            "wait_for_loop_count": 7
        },
        {
            "message": "Add a command inside the loop - press UP to go forward!",
            "wait_for": "forward",
            "hint": "UP = Move forward"
        },
        {
            "message": "Close the loop with L!",
            "wait_for": "loop_close",
            "hint": "L = Close loop"
        },
        {
            "message": "Press R to run! Notice how few instructions you needed to get to the end of the corridor!",
            "wait_for": "run",
            "hint": "R = Run"
        },

        {
            "message": "To get around the corner, turn RIGHT, walk FORWARD twice, and turn RIGHT again! ",
            "wait_for": "turn_right",
            "hint": "turn right, forward, forward, turn right."
        },
        {
            "message": "To get around the corner, turn RIGHT, walk FORWARD twice, and turn RIGHT again! ",
            "wait_for": "forward",
            "hint": "turn right, forward, forward, turn right."
        },
        {
            "message": "To get around the corner, turn RIGHT, walk FORWARD twice, and turn RIGHT again! ",
            "wait_for": "forward",
            "hint": "turn right, forward, forward, turn right."
        },
        {
            "message": "To get around the corner, turn RIGHT, walk FORWARD twice, and turn RIGHT again! ",
            "wait_for": "turn_right",
            "hint": "turn right, forward, forward, turn right."
        },

        {
            "message": "Press R to run your sequence and see how far you have gotten!",
            "wait_for": "run",
            "hint": "R = Run"
        },


        {
            "message": "The next corridor is just as long as the first one! Try to make another loop to get to the end!",
            "wait_for": "loop_open",
            "hint": "L = Start loop, K = increase loop count"
            
        },
        {
            "message": "Try to make loop count = 7. K = increase, L = confirm!",
            "wait_for": "loop_confirm",
            "hint": "K = increase, L = confirm",
            "wait_for_loop_count": 7
        },
        {
            "message": "Add a command inside the loop - press UP to go forward!",
            "wait_for": "forward",
            "hint": "UP = Move forward"
        },
        {
            "message": "Close the loop with L!",
            "wait_for": "loop_close",
            "hint": "L = Close loop"
        },

        {
            "message": "Press R to run your very efficient loop sequence!",
            "wait_for": "run",
            "hint": "R = Run"
        },



    
    ],

    "tutorial3.txt": [
    {
        "message": "See the yellow key ahead? You need it to open the locked door. Move forward to pick it up and try running it!",
        "wait_for": "forward",
        "hint": "UP = Move forward"
    },
        {
        "message": "See the yellow key ahead? You need it to open the locked door. Move forward to pick it up and try running it!",
        "wait_for": "forward",
        "hint": "UP = Move forward"
    },
        {
        "message": "See the yellow key ahead? You need it to open the locked door. Move forward to pick it up and try running it!",
        "wait_for": "forward",
        "hint": "UP = Move forward"
    },

    {
        "message": "Run to check whether your sequence reaches the key!",
        "wait_for": "run",
        "hint": "R = Run when ready"
    },

    {
        "message": "You picked up the key! Now look out — there is an enemy patrolling below. Plan a route that avoids it!",
        "wait_for": "forward",
        "hint": "Plan a movement sequence to avoid the enemy!"
    },
    {
        "message": "You picked up the key! Now look out — there is an enemy patrolling below. Plan a route that avoids it!",
        "wait_for": "turn_right",
        "hint": "Plan a movement sequence to avoid the enemy!"
    },
    {
        "message": "You picked up the key! Now look out — there is an enemy patrolling below. Plan a route that avoids it!",
        "wait_for": "forward",
        "hint": "Plan a movement sequence to avoid the enemy!"
    },
    {
        "message": "You picked up the key! Now look out — there is an enemy patrolling below. Plan a route that avoids it!",
        "wait_for": "forward",
        "hint": "Plan a movement sequence to avoid the enemy!"
    },
    {
        "message": "You picked up the key! Now look out — there is an enemy patrolling below. Plan a route that avoids it!",
        "wait_for": "forward",
        "hint": "Plan a movement sequence to avoid the enemy!"
    },
    {
        "message": "You picked up the key! Now look out — there is an enemy patrolling below. Plan a route that avoids it!",
        "wait_for": "forward",
        "hint": "Plan a movement sequence to avoid the enemy!"
    },
    {
        "message": "The enemy moves back and forth. Check if your sequence avoids it! press R to run!",
        "wait_for": "run",
        "hint": "R = Run"
    },
    {
        "message": "Almost there! The locked door is just ahead! you have the key so just turn and walk into it!",
        "wait_for": "turn_right",
        "hint": "turn right and walk to the door!"
    },
    {
        "message": "Almost there! The locked door is just ahead! you have the key so just turn and walk into it!",
        "wait_for": "forward",
        "hint": "turn right and walk to the door!"
    },
    {
        "message": "Almost there! The locked door is just ahead! you have the key so just walk into it!",
        "wait_for": "run",
        "hint": "R = Run"
    },
    {
        "message": "Great! Now finish the sequence by turning and walking to the exit!",
        "wait_for": "turn_left",
        "hint": "Turn and walk out!"
    },
    {
        "message": "Great! Now finish the sequence by turning and walking to the exit!",
        "wait_for": "forward",
        "hint": "Turn and walk out!"
    },
    {
        "message": "Great! Now finish the sequence by turning and walking to the exit!",
        "wait_for": "forward",
        "hint": "Turn and walk out!"
    },
],

    
}
DEFAULT_STEPS = [
    {
        "message": "Press UP to move forward!",
        "wait_for": "forward",
        "hint": "UP = Move forward"
    },
    {
        "message": "Press R to run!",
        "wait_for": "run",
        "hint": "R = Run"
    },
]


class Tutorial:
    def __init__(self, map_name=""):
        self.steps = TUTORIAL_STEPS.get(map_name, DEFAULT_STEPS)
      
        self.step_index = 0
        self.complete = False
        self.message = self.steps[0]["message"]
        #antingen kan man vänta på en key press eller att den är på en viss koordinat
        self.waiting_for_any_key = self.steps[0]["wait_for"] is None
        self.waiting_for_tile = self.steps[0].get("wait_for_tile", None)

    def current_step(self):
        if self.complete:
            return None
        return self.steps[self.step_index]

    def handle_any_key(self):
        step = self.current_step()
        if step and step["wait_for"] is None:
            self.step_index += 1
            if self.step_index >= len(self.steps):
                self.complete =True
                #self.message = "Great job! You know the basics."
            else:
                self.message = self.steps[self.step_index]["message"]
            return True
        return False



    def handle_command(self, cmd):
        #om spelaren lagt till rätt kommanda, return true
        step = self.current_step()
        if not step:
            return True
        if cmd == step["wait_for"]:
            self.step_index += 1
            if self.step_index >= len(self.steps):
                self.complete = True
                self.message = "Great job!"
            else:
                self.message = self.steps[self.step_index]["message"]
            return True
        else: 
            self.message = f"Try {step['hint']}"
            return False
        
    def advance(self):
        self.step_index +=1
        if self.step_index >= len(self.steps):
            self.complete = True
            #self.message = "Great job! You know the basics."
        else: 
            step = self.steps[self.step_index]
            self.message = step["message"]
            self.waiting_for_any_key = step["wait_for"] is None
            self.waiting_for_tile = step.get("wait_for_tile", None)
            
       
    def check_tile(self, robot_x, robot_y):
        if self.waiting_for_tile:
            if (robot_x, robot_y) == self.waiting_for_tile:
                self.advance()
                return True
    

    def handle_loop_confirm(self, loop_count=None):
        step = self.current_step()
        if step and step["wait_for"] == "loop_confirm":
            required_loop_count = step.get("wait_for_loop_count", None)
            if required_loop_count is not None and loop_count != required_loop_count:
                #print("Make the loop repeat {requred_loop_count} times. Current count: {loop_count}")
                return False
            self.advance()
            return True
        return False
        
    def handle_run(self):
        #
        step = self.current_step()
        if step and step["wait_for"] == "run":
            self.step_index += 1
            if self.step_index >= len(self.steps):
                self.complete = True
                #self.message = "Great job! You know the basics."
            else:
                self.message = self.steps[self.step_index]["message"]
            return True
        return False
    
    @property 
    def is_complete(self):
        return self.complete
