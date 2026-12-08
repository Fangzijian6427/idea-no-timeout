# -*- coding: utf-8 -*-
"""生成填好数据的演示页，供无头浏览器截图核对版式。"""
import io
from pathlib import Path

root = Path(__file__).resolve().parents[2]
src = (root / "output" / "学习规划报告" / "index.standalone.html").read_text(encoding="utf-8")
demo = """<script>
window.addEventListener('load', function(){
  document.getElementById('studentName').value='小明';
  document.getElementById('studentGrade').value='三年级';
  document.getElementById('studyCourse').value='Python';
  updateStageOptions();
  document.getElementById('currentStage').value='P3';
  refresh();
});
</script>
</body>"""
out = Path(r"C:\Users\fangz\AppData\Local\Temp\demo-plan.html")
io.open(out, "w", encoding="utf-8").write(src.replace("</body>", demo, 1))
print("ok", out)
