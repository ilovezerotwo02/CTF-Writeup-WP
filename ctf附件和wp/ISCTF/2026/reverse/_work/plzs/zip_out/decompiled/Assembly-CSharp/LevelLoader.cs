using System;
using System.IO;
using UnityEngine;

namespace OldWorld
{
	// Token: 0x0200000B RID: 11
	public static class LevelLoader
	{
		// Token: 0x06000091 RID: 145 RVA: 0x0000A710 File Offset: 0x00008910
		public static LevelData Load()
		{
			LevelData levelData = JsonUtility.FromJson<LevelData>(File.ReadAllText(Path.Combine(Application.streamingAssetsPath, "level.json")));
			if (levelData == null || levelData.floors == null || levelData.floors.Length < 2)
			{
				throw new Exception("level.json load failed");
			}
			return levelData;
		}

		// Token: 0x06000092 RID: 146 RVA: 0x0000A75C File Offset: 0x0000895C
		public static Color Hex(string s)
		{
			if (string.IsNullOrEmpty(s))
			{
				return Color.white;
			}
			s = s.Trim().TrimStart('#');
			if (s.Length < 6)
			{
				return Color.white;
			}
			Color color;
			try
			{
				byte b = Convert.ToByte(s.Substring(0, 2), 16);
				byte b2 = Convert.ToByte(s.Substring(2, 2), 16);
				byte b3 = Convert.ToByte(s.Substring(4, 2), 16);
				color = new Color32(b, b2, b3, byte.MaxValue);
			}
			catch
			{
				color = Color.white;
			}
			return color;
		}

		// Token: 0x06000093 RID: 147 RVA: 0x0000A7F4 File Offset: 0x000089F4
		public static Color SectionColor(LevelData level, int index)
		{
			if (level.sections == null || level.sections.Length == 0)
			{
				return Color.white;
			}
			index = Mathf.Clamp(index, 0, level.sections.Length - 1);
			return LevelLoader.Hex(level.sections[index].color);
		}

		// Token: 0x06000094 RID: 148 RVA: 0x0000A834 File Offset: 0x00008A34
		public static int SectionAt(LevelData level, float t)
		{
			if (level.sections == null)
			{
				return 0;
			}
			for (int i = 0; i < level.sections.Length; i++)
			{
				if (t >= level.sections[i].t0 - 0.0001f && t < level.sections[i].t1 + 0.0001f)
				{
					return i;
				}
			}
			return Mathf.Max(0, level.sections.Length - 1);
		}

		// Token: 0x06000095 RID: 149 RVA: 0x0000A89C File Offset: 0x00008A9C
		public static float ShortSweep(FloorData f)
		{
			float num;
			for (num = f.sweep; num > 3.1415927f; num -= 6.2831855f)
			{
			}
			while (num < -3.1415927f)
			{
				num += 6.2831855f;
			}
			if (Mathf.Abs(num) < 0.001f)
			{
				num = 6.2831855f;
			}
			return num;
		}
	}
}
