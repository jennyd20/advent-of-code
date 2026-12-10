<div id="input" style="display:none">
turn off 0,0 through 0,0
turn on 0,0 through 0,0
toggle 0,0 through 0,0
toggle 1,1 through 1,1
</div>

<script>
var input = document.getElementById("input").innerText;
var inputStringArray = input.trim().split("\n");

var size = 1000;
var lightMatrix = create2DArray(size);
var lightCount = 0;

for (var i = 0; i < inputStringArray.length; i++) {
    // Parse instruction and coordinates
    var splitInstructions = inputStringArray[i].split(" ");

    var corner2 = splitInstructions[splitInstructions.length - 1];
    var corner1 = splitInstructions[splitInstructions.length - 3];
    var inst = splitInstructions[splitInstructions.length - 4];

    var coords2 = corner2.split(",");
    var coords1 = corner1.split(",");
    var x1 = Number(coords1[0]);
    var y1 = Number(coords1[1]);
    var x2 = Number(coords2[0]);
    var y2 = Number(coords2[1]);

    // Execute appropriate instruction on each coordinate between coordinate pairs
    for (var j = x1; j <= x2; j++) {
        for (var k = y1; k <= y2; k++) {
            updateLightPart2(j, k, inst);
        }
    }
}

document.write("Lights on: " + lightCount + "<br>");


// ----- Methods -----
function create2DArray(size) {
    var arr = [];
    for (var i = 0; i < size; i++) {
        arr[i] = [];
    }
    return arr;
}


function updateLightPart1(x, y, instruction) {
    //document.write("Updating light: " + x + ", " + y + " with instruction " + instruction + "<br>");
    var lightWasOn = lightMatrix[x][y];
    //document.write("lightWasOn: " + lightWasOn + "<br>");
    var lightIsOn;
    
    switch(instruction) {
        case "on" :
            lightIsOn = true;
            break;
        case "off" :
            lightIsOn = false;
            break;
        case "toggle" :
            lightIsOn = !lightWasOn;
            break;
        default :
            document.write("Something went wrong.<br>");
    }
    //document.write("lightIsOn: " + lightIsOn + "<br>");
    lightMatrix[x][y] = lightIsOn;

    // Negate lightWasOn to turn to boolean, because first access will be undefined
    if (!lightWasOn == lightIsOn) {
       lightIsOn ? lightCount++ : lightCount--;
    }
    //document.write("lightCount: " + lightCount + "<br><br>");
}


function updateLightPart2(x, y, instruction) {
    //document.write("Updating light: " + x + ", " + y + " with instruction " + instruction + "<br>");
    var oldLightValue = lightMatrix[x][y] || 0;
    var newLightValue;
    
    switch(instruction) {
        case "on" :
            newLightValue = oldLightValue + 1;
            lightCount++;
            break;
        case "off" :
            if (oldLightValue > 0) {
                newLightValue = oldLightValue - 1;
                lightCount--;
            } else {
               newLightValue = oldLightValue;
            }
            break;
        case "toggle" :
            newLightValue = oldLightValue + 2;
            lightCount += 2;
            break;
        default :
            document.write("Something went wrong.<br>");
    }
    lightMatrix[x][y] = newLightValue;
    //document.write("lightCount: " + lightCount + "<br><br>");
}
</script>
