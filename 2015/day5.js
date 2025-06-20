<div id="input" style="display:none">
ugknbfddgicrmopn
aaa
jchzalrnumimnmhp
haegwjzuvuyypxyu
dvszwmarrgswjxmb
</div>

<script>
var input = document.getElementById("input").innerText;
var inputStringArray = input.split("\n");

var niceCount = 0;
var naughtyCount = 0;

// Empty elements for newlines at beginning and end of the array
for (var i = 1; i < inputStringArray.length - 1; i++) {
    var input = inputStringArray[i];
    if (isNicePart2(input)) {
        document.write("Input: " + input + " is nice.<br>");
        niceCount++;
    } else {
        document.write("Input: " + input + " is naughty.<br>");
        naughtyCount++;
    }
}



/* Part 2 */
function isNicePart2(input) {
    return appearTwiceNoOverlap(input) &&
        repeatWithSomethingBetween(input);
}

/* It contains a pair of any two letters that appears at
   least twice in the string without overlapping, like
   xyxy (xy) or aabcdefgaa (aa), but not like aaa (aa, 
   but it overlaps).*/
function appearTwiceNoOverlap(input) {
    var re = new RegExp("(\\w\\w).*\\1");
    return re.test(input);
}

/* It contains at least one letter which repeats with
   exactly one letter between them, like xyx, abcdefeghi
   (efe), or even aaa. */
function repeatWithSomethingBetween(input) {
    var re = new RegExp("(.).\\1");
    return re.test(input);
}



/* Part 1 */
function isNicePart1(input) {
    return hasNoIllegalStrings(input) &&
        hasNumVowels(input, 3) &&
        hasRepeatingLetters(input, 2);
}

// Check for illegal strings (ab, cd, pq, or xy)
function hasNoIllegalStrings (input) {
    return input.indexOf("ab") < 0 &&
        input.indexOf("cd") < 0 &&
        input.indexOf("pq") < 0 &&
        input.indexOf("xy") < 0;
}


// Check for three vowels (aeiou)
function hasNumVowels(input, numVowels) {
    var matches = input.match(/[aeiou]/g) || [];
    return matches.length >= numVowels;
}

// Check for repeating letters (if numRepeats = 2, then match aa, bb, cc, etc.)
function hasRepeatingLetters(input, numRepeats) {
    var re = new RegExp("(.)\\1{" + (numRepeats - 1) + "}");
    return re.test(input);
}

document.write("Nice count: " + niceCount + "<br>");
document.write("Naughty count: " + naughtyCount + "<br>");
</script>
