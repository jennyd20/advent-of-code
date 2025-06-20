<script src="http://crypto-js.googlecode.com/svn/tags/3.1.2/build/rollups/md5.js"></script>
<script>
var key = "yzbqklnj";

// Part 1: five zeroes.  Part 2: six zeroes.
var compareString = "00000";

for (var i = 1; i < 10000000; i++) {
	var input = key + i;
	//document.write(input + "<br>");
	var hash = CryptoJS.MD5(input);
	//document.write(hash + "<br>");
	//document.write("<br>");

	if (hash.toString().substr(0, compareString.length) == compareString ) {
		document.write(i + "<br>");
		break;
    }
}
document.write("Done" + "<br>");
</script>
