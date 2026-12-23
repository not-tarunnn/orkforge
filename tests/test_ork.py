import os, sys, tempfile, zipfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "OpenRocketImporter"))
import ork

XML = """<openrocket><rocket><name>T</name><subcomponents><stage><subcomponents>
<nosecone><length>0.1</length><thickness>0.002</thickness><shape>ogive</shape><aftradius>auto</aftradius>
<aftshoulderradius>0.018</aftshoulderradius><aftshoulderlength>0.02</aftshoulderlength>
<aftshoulderthickness>0.002</aftshoulderthickness></nosecone>
<bodytube><length>0.3</length><thickness>0.001</thickness><radius>0.02</radius><subcomponents>
<trapezoidfinset><fincount>3</fincount><rootchord>0.06</rootchord><tipchord>0.03</tipchord>
<sweeplength>0.02</sweeplength><height>0.04</height><thickness>0.003</thickness></trapezoidfinset>
<innertube><length>0.07</length><outerradius>0.0095</outerradius><thickness>0.0005</thickness></innertube>
<centeringring><length>0.003</length><outerradius>auto</outerradius><innerradius>auto</innerradius></centeringring>
</subcomponents></bodytube></subcomponents></stage></subcomponents></rocket></openrocket>"""

f = os.path.join(tempfile.mkdtemp(), "t.ork")
with zipfile.ZipFile(f, "w") as z: z.writestr("rocket.ork", XML)
name, parts, warns = ork.parse(f)
nose, tube, fins, inner, cr = parts
assert abs(max(p[1] for p in nose["profiles"][0][0]) - 2.0) < 1e-6
assert max(p[0] for s in tube["profiles"][0] for p in s) == 40
assert len(fins["angles"]) == 3 and fins["points"][-1] == (40, 2)
assert abs(cr["profiles"][0][0][0][1] - 0.95) < 1e-6
assert abs(cr["profiles"][0][1][1][1] - 1.9) < 1e-6
print("parser tests passed", warns)
