using System;
using System.Collections.Generic;
using UnityEngine;

namespace OldWorld
{
	// Token: 0x0200000C RID: 12
	public class TrackView : MonoBehaviour
	{
		// Token: 0x06000096 RID: 150 RVA: 0x0000A8E8 File Offset: 0x00008AE8
		public void Init(LevelData level, MeshFilter filter)
		{
			this.L = level;
			this.mf = filter;
			this.mesh = new Mesh();
			this.mesh.indexFormat = 1;
			this.mf.sharedMesh = this.mesh;
		}

		// Token: 0x06000097 RID: 151 RVA: 0x0000A920 File Offset: 0x00008B20
		public void SetActive(int idx)
		{
			this.active = idx;
			this.Rebuild();
		}

		// Token: 0x06000098 RID: 152 RVA: 0x0000A92F File Offset: 0x00008B2F
		public void SetActive2(int idx)
		{
			this.active2 = idx;
			this.Rebuild();
		}

		// Token: 0x06000099 RID: 153 RVA: 0x0000A940 File Offset: 0x00008B40
		private void Rebuild()
		{
			if (this.L == null || this.mesh == null)
			{
				return;
			}
			int num = this.L.floors.Length;
			int num2 = Mathf.Max(0, this.active - 1);
			int num3 = Mathf.Min(num - 1, this.active + 2);
			List<Vector3> list = new List<Vector3>();
			List<Color> list2 = new List<Color>();
			List<int> list3 = new List<int>();
			for (int i = num2; i <= num3; i++)
			{
				FloorData floorData = this.L.floors[i];
				int num4 = i - this.active;
				float num5 = ((num4 < 0) ? 0.22f : ((num4 >= 2) ? 0.35f : 1f));
				Color color = LevelLoader.SectionColor(this.L, floorData.sec);
				Mesh mesh = TrackView.TileOutline(floorData);
				if (mesh != null && floorData.spin == 0)
				{
					Color color2;
					color2..ctor(color.r, color.g, color.b, 0.95f * num5);
					TrackView.Append(list, list2, list3, mesh, color2, floorData.x, floorData.y);
				}
				if (floorData.spin != 0)
				{
					TrackView.AddRing(list, list2, list3, new Vector2(floorData.x, floorData.y), 0.115f, 0.15f, new Color(1f, 1f, 1f, 0.85f * num5), 24);
					TrackView.AddRing(list, list2, list3, new Vector2(floorData.x, floorData.y), 0.17f, 0.196f, new Color(1f, 1f, 1f, 0.45f * num5), 24);
					TrackView.AddDisc(list, list2, list3, new Vector2(floorData.x, floorData.y), 0.03f, new Color(1f, 1f, 1f, 0.95f * num5), 10);
				}
				if (floorData.hold > 0f)
				{
					TrackView.AddRing(list, list2, list3, new Vector2(floorData.x, floorData.y), 0.14f, 0.17f, new Color(0.55f, 0.95f, 1f, 0.85f * num5), 4);
				}
				Vector2 vector;
				vector..ctor(floorData.x, floorData.y);
				TrackView.AddDisc(list, list2, list3, vector, 0.13f, new Color(color.r, color.g, color.b, 0.1f * num5), 16);
				TrackView.AddDiamond(list, list2, list3, vector, (num4 == 1) ? 0.09f : 0.045f, new Color(color.r, color.g, color.b, ((num4 == 1) ? 1f : 0.72f) * num5));
				if (floorData.twirl != 0)
				{
					TrackView.AddRing(list, list2, list3, vector, 0.075f, 0.098f, new Color(1f, 1f, 1f, 0.85f * num5), 20);
				}
				if (floorData.pseudo != 0)
				{
					TrackView.AddRing(list, list2, list3, vector, 0.105f, 0.128f, new Color(0.8f, 0.42f, 1f, 0.9f * num5), 20);
					TrackView.AddDisc(list, list2, list3, vector, 0.028f, new Color(1f, 1f, 1f, 0.92f * num5), 10);
				}
				if (num4 == 1)
				{
					TrackView.AddRing(list, list2, list3, vector, 0.125f, 0.15f, new Color(1f, 1f, 1f, 0.55f), 28);
					TrackView.AddDisc(list, list2, list3, vector, 0.03f, new Color(1f, 1f, 1f, 0.95f), 10);
				}
			}
			if (this.L.floors2 != null && this.L.floors2.Length != 0 && this.active2 >= 0)
			{
				int num6 = this.L.floors2.Length;
				int num7 = Mathf.Max(0, this.active2 - 2);
				int num8 = Mathf.Min(num6 - 1, this.active2 + 2);
				for (int j = num7; j <= num8; j++)
				{
					FloorData floorData2 = this.L.floors2[j];
					int num9 = j - this.active2;
					float num10 = ((num9 < 0) ? 0.3f : ((num9 >= 2) ? 0.45f : 1f));
					Vector2 vector2;
					vector2..ctor(floorData2.x, floorData2.y);
					TrackView.AddDisc(list, list2, list3, vector2, 0.085f, new Color(0.8f, 0.42f, 1f, 0.14f * num10), 12);
					TrackView.AddDiamond(list, list2, list3, vector2, (num9 == 0) ? 0.075f : 0.045f, new Color(0.8f, 0.42f, 1f, 0.92f * num10));
					if (num9 == 0)
					{
						TrackView.AddRing(list, list2, list3, vector2, 0.105f, 0.125f, new Color(1f, 1f, 1f, 0.5f), 20);
					}
				}
			}
			this.mesh.Clear();
			this.mesh.SetVertices(list);
			this.mesh.SetColors(list2);
			this.mesh.SetTriangles(list3, 0);
			this.mesh.RecalculateBounds();
		}

		// Token: 0x0600009A RID: 154 RVA: 0x0000AEB8 File Offset: 0x000090B8
		private static void Append(List<Vector3> v, List<Color> c, List<int> t, Mesh src, Color col, float ox, float oy)
		{
			int count = v.Count;
			Vector3[] vertices = src.vertices;
			for (int i = 0; i < vertices.Length; i++)
			{
				v.Add(new Vector3(vertices[i].x + ox, vertices[i].y + oy, 0f));
				c.Add(col);
			}
			int[] triangles = src.triangles;
			for (int j = 0; j < triangles.Length; j++)
			{
				t.Add(count + triangles[j]);
			}
		}

		// Token: 0x0600009B RID: 155 RVA: 0x0000AF3C File Offset: 0x0000913C
		private static Mesh TileOutline(FloorData f)
		{
			string text = f.entry.ToString("F4") + "|" + f.exit.ToString("F4");
			Mesh mesh;
			if (TrackView.outlineCache.TryGetValue(text, ref mesh))
			{
				return mesh;
			}
			GameObject gameObject = new GameObject("TileTmp");
			gameObject.AddComponent<MeshFilter>();
			gameObject.AddComponent<MeshRenderer>();
			FloorMesh floorMesh = gameObject.AddComponent<FloorMesh>();
			floorMesh._angle0 = Mathf.Repeat(90f - f.entry * 57.29578f, 360f);
			floorMesh._angle1 = Mathf.Repeat(90f - f.exit * 57.29578f, 360f);
			floorMesh._length = 1.06f;
			floorMesh._width = 0.9f;
			floorMesh._curvaturePoints = 40;
			floorMesh._isSprite = false;
			floorMesh._isHexagon = false;
			floorMesh.UpdateMesh();
			Mesh sharedMesh = gameObject.GetComponent<MeshFilter>().sharedMesh;
			Mesh mesh2 = null;
			if (sharedMesh != null)
			{
				List<Vector2> list = TrackView.OuterLoop(sharedMesh);
				if (list != null && list.Count >= 3)
				{
					mesh2 = TrackView.Outline(list, 0.03f);
				}
			}
			Object.DestroyImmediate(gameObject);
			TrackView.outlineCache[text] = mesh2;
			return mesh2;
		}

		// Token: 0x0600009C RID: 156 RVA: 0x0000B064 File Offset: 0x00009264
		private static List<Vector2> OuterLoop(Mesh m)
		{
			Dictionary<long, int> dictionary = new Dictionary<long, int>();
			int[] triangles = m.triangles;
			for (int i = 0; i < triangles.Length; i += 3)
			{
				TrackView.AddEdge(dictionary, triangles[i], triangles[i + 1]);
				TrackView.AddEdge(dictionary, triangles[i + 1], triangles[i + 2]);
				TrackView.AddEdge(dictionary, triangles[i + 2], triangles[i]);
			}
			Dictionary<int, List<int>> dictionary2 = new Dictionary<int, List<int>>();
			foreach (KeyValuePair<long, int> keyValuePair in dictionary)
			{
				if (keyValuePair.Value == 1)
				{
					int num = (int)(keyValuePair.Key >> 32);
					int num2 = (int)(keyValuePair.Key & (long)((ulong)(-1)));
					TrackView.Link(dictionary2, num, num2);
					TrackView.Link(dictionary2, num2, num);
				}
			}
			List<Vector2> list = null;
			float num3 = 0f;
			HashSet<long> hashSet = new HashSet<long>();
			foreach (KeyValuePair<int, List<int>> keyValuePair2 in dictionary2)
			{
				foreach (int num4 in keyValuePair2.Value)
				{
					if (TrackView.Mark(hashSet, keyValuePair2.Key, num4))
					{
						List<int> list2 = new List<int>();
						list2.Add(keyValuePair2.Key);
						int num5 = keyValuePair2.Key;
						int num6 = num4;
						int num7 = 0;
						while (num6 != keyValuePair2.Key && num7++ < 8192)
						{
							list2.Add(num6);
							int num8 = -1;
							foreach (int num9 in dictionary2[num6])
							{
								if (num9 != num5 && !TrackView.Has(hashSet, num6, num9))
								{
									num8 = num9;
									break;
								}
							}
							if (num8 < 0)
							{
								break;
							}
							TrackView.Mark(hashSet, num6, num8);
							num5 = num6;
							num6 = num8;
						}
						if (list2.Count >= 3)
						{
							float num10 = 0f;
							Vector3[] vertices = m.vertices;
							for (int j = 0; j < list2.Count; j++)
							{
								Vector2 vector;
								vector..ctor(vertices[list2[j]].x, vertices[list2[j]].y);
								Vector2 vector2;
								vector2..ctor(vertices[list2[(j + 1) % list2.Count]].x, vertices[list2[(j + 1) % list2.Count]].y);
								num10 += vector.x * vector2.y - vector2.x * vector.y;
							}
							num10 = Mathf.Abs(num10) * 0.5f;
							if (num10 > num3)
							{
								num3 = num10;
								list = new List<Vector2>();
								for (int k = 0; k < list2.Count; k++)
								{
									list.Add(new Vector2(vertices[list2[k]].x, vertices[list2[k]].y));
								}
							}
						}
					}
				}
			}
			return list;
		}

		// Token: 0x0600009D RID: 157 RVA: 0x0000B410 File Offset: 0x00009610
		private static void AddEdge(Dictionary<long, int> d, int a, int b)
		{
			long num = ((a < b) ? (((long)a << 32) | (long)((ulong)b)) : (((long)b << 32) | (long)((ulong)a)));
			if (d.ContainsKey(num))
			{
				long num2 = num;
				int num3 = d[num2];
				d[num2] = num3 + 1;
				return;
			}
			d[num] = 1;
		}

		// Token: 0x0600009E RID: 158 RVA: 0x0000B45A File Offset: 0x0000965A
		private static void Link(Dictionary<int, List<int>> d, int a, int b)
		{
			if (!d.ContainsKey(a))
			{
				d[a] = new List<int>();
			}
			d[a].Add(b);
		}

		// Token: 0x0600009F RID: 159 RVA: 0x0000B47E File Offset: 0x0000967E
		private static long EK(int a, int b)
		{
			if (a >= b)
			{
				return ((long)b << 32) | (long)((ulong)a);
			}
			return ((long)a << 32) | (long)((ulong)b);
		}

		// Token: 0x060000A0 RID: 160 RVA: 0x0000B495 File Offset: 0x00009695
		private static bool Has(HashSet<long> s, int a, int b)
		{
			return s.Contains(TrackView.EK(a, b));
		}

		// Token: 0x060000A1 RID: 161 RVA: 0x0000B4A4 File Offset: 0x000096A4
		private static bool Mark(HashSet<long> s, int a, int b)
		{
			return s.Add(TrackView.EK(a, b));
		}

		// Token: 0x060000A2 RID: 162 RVA: 0x0000B4B4 File Offset: 0x000096B4
		private static Mesh Outline(List<Vector2> poly, float w)
		{
			List<Vector3> list = new List<Vector3>();
			List<Color> list2 = new List<Color>();
			List<int> list3 = new List<int>();
			float num = w * 0.5f;
			int count = poly.Count;
			for (int i = 0; i < count; i++)
			{
				Vector2 vector = poly[i];
				Vector2 vector2 = poly[(i + 1) % count];
				Vector2 vector3 = vector2 - vector;
				if (vector3.sqrMagnitude >= 1E-09f)
				{
					vector3.Normalize();
					Vector2 vector4 = new Vector2(-vector3.y, vector3.x) * num;
					int count2 = list.Count;
					list.Add(new Vector3(vector.x + vector4.x, vector.y + vector4.y, 0f));
					list.Add(new Vector3(vector.x - vector4.x, vector.y - vector4.y, 0f));
					list.Add(new Vector3(vector2.x + vector4.x, vector2.y + vector4.y, 0f));
					list.Add(new Vector3(vector2.x - vector4.x, vector2.y - vector4.y, 0f));
					for (int j = 0; j < 4; j++)
					{
						list2.Add(Color.white);
					}
					list3.Add(count2);
					list3.Add(count2 + 1);
					list3.Add(count2 + 3);
					list3.Add(count2);
					list3.Add(count2 + 3);
					list3.Add(count2 + 2);
				}
			}
			Mesh mesh = new Mesh();
			mesh.SetVertices(list);
			mesh.SetColors(list2);
			mesh.SetTriangles(list3, 0);
			mesh.RecalculateBounds();
			return mesh;
		}

		// Token: 0x060000A3 RID: 163 RVA: 0x0000B688 File Offset: 0x00009888
		private static void AddDisc(List<Vector3> v, List<Color> c, List<int> t, Vector2 p, float r, Color col, int seg)
		{
			int count = v.Count;
			v.Add(new Vector3(p.x, p.y, 0f));
			c.Add(col);
			for (int i = 0; i <= seg; i++)
			{
				float num = (float)i * 3.1415927f * 2f / (float)seg;
				v.Add(new Vector3(p.x + Mathf.Cos(num) * r, p.y + Mathf.Sin(num) * r, 0f));
				c.Add(col);
			}
			for (int j = 0; j < seg; j++)
			{
				t.Add(count);
				t.Add(count + 1 + j);
				t.Add(count + 2 + j);
			}
		}

		// Token: 0x060000A4 RID: 164 RVA: 0x0000B744 File Offset: 0x00009944
		private static void AddDiamond(List<Vector3> v, List<Color> c, List<int> t, Vector2 p, float r, Color col)
		{
			int count = v.Count;
			v.Add(new Vector3(p.x, p.y + r, 0f));
			v.Add(new Vector3(p.x + r, p.y, 0f));
			v.Add(new Vector3(p.x, p.y - r, 0f));
			v.Add(new Vector3(p.x - r, p.y, 0f));
			for (int i = 0; i < 4; i++)
			{
				c.Add(col);
			}
			t.Add(count);
			t.Add(count + 1);
			t.Add(count + 2);
			t.Add(count);
			t.Add(count + 2);
			t.Add(count + 3);
		}

		// Token: 0x060000A5 RID: 165 RVA: 0x0000B81C File Offset: 0x00009A1C
		private static void AddRing(List<Vector3> v, List<Color> c, List<int> t, Vector2 p, float r0, float r1, Color col, int seg)
		{
			int count = v.Count;
			for (int i = 0; i <= seg; i++)
			{
				float num = (float)i * 3.1415927f * 2f / (float)seg;
				float num2 = Mathf.Cos(num);
				float num3 = Mathf.Sin(num);
				v.Add(new Vector3(p.x + num2 * r0, p.y + num3 * r0, 0f));
				v.Add(new Vector3(p.x + num2 * r1, p.y + num3 * r1, 0f));
				c.Add(col);
				c.Add(col);
			}
			for (int j = 0; j < seg; j++)
			{
				int num4 = count + j * 2;
				t.Add(num4);
				t.Add(num4 + 1);
				t.Add(num4 + 3);
				t.Add(num4);
				t.Add(num4 + 3);
				t.Add(num4 + 2);
			}
		}

		// Token: 0x040000DA RID: 218
		private LevelData L;

		// Token: 0x040000DB RID: 219
		private Mesh mesh;

		// Token: 0x040000DC RID: 220
		private MeshFilter mf;

		// Token: 0x040000DD RID: 221
		private int active = -1;

		// Token: 0x040000DE RID: 222
		private int active2 = -1;

		// Token: 0x040000DF RID: 223
		private const float TileLength = 1.06f;

		// Token: 0x040000E0 RID: 224
		private const float TileWidth = 0.9f;

		// Token: 0x040000E1 RID: 225
		private const float OutlineWidth = 0.03f;

		// Token: 0x040000E2 RID: 226
		private static Dictionary<string, Mesh> outlineCache = new Dictionary<string, Mesh>();
	}
}
