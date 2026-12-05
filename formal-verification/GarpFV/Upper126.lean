import GarpFV.WindowRefutation

namespace GarpFV.IMP002

-- Source member SHA-256: 7d1162c4dd2bed3ff34ca4bb9397898fa84dbb6f76dc32b7b0701b678bce0c92
private def pinned126 : List ℕ := [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97, 101, 103, 107, 109, 113]
private def starts126 : List ℕ := [25, 32, 55, 62, 74, 85, 93, 115, 121, 122]
private def upper126 : WindowRefutation :=
  .split 25
    (.split 32
      (.split 55
        (.collision 11 25 5 55)
        (.split 85
          (.collision 17 25 5 85)
          (.split 62
            (.collision 43 62 31 86)
            (.split 115
              (.collision 23 25 5 115)
              (.split 122
                (.collision 61 86 43 122)
                (.split 93
                  (.collision 41 93 31 123)
                  (.collision 47 86 43 94)
                  (.collision 19 25 5 95)
                  (.collision 41 96 32 123))
                (.collision 31 116 29 124)
                (.collision 25 25 5 125))
              (.collision 13 63 7 117)
              (.collision 59 86 43 118))
            (.collision 43 64 32 86)
            (.collision 13 25 5 65))
          (.split 93
            (.collision 31 87 29 93)
            (.split 62
              (.collision 47 62 31 94)
              (.split 115
                (.collision 23 25 5 115)
                (.split 122
                  (.collision 61 94 47 122)
                  (.collision 41 87 29 123)
                  (.collision 31 116 29 124)
                  (.collision 25 25 5 125))
                (.collision 13 63 7 117)
                (.collision 59 94 47 118))
              (.collision 47 64 32 94)
              (.collision 13 25 5 65))
            (.collision 19 25 5 95)
            (.collision 32 87 29 96))
          (.collision 11 56 7 88))
        (.split 93
          (.collision 31 57 19 93)
          (.split 62
            (.collision 47 62 31 94)
            (.split 85
              (.collision 17 25 5 85)
              (.collision 47 86 43 94)
              (.collision 29 57 19 87)
              (.split 115
                (.collision 23 25 5 115)
                (.split 122
                  (.collision 61 94 47 122)
                  (.collision 41 57 19 123)
                  (.collision 31 116 29 124)
                  (.collision 25 25 5 125))
                (.collision 13 63 7 117)
                (.collision 59 94 47 118)))
            (.collision 47 64 32 94)
            (.collision 13 25 5 65))
          (.collision 5 57 3 95)
          (.collision 32 57 19 96))
        (.split 62
          (.collision 31 58 29 62)
          (.split 115
            (.collision 23 25 5 115)
            (.collision 58 58 29 116)
            (.collision 13 63 7 117)
            (.collision 58 59 29 118))
          (.collision 32 58 29 64)
          (.collision 13 25 5 65)))
      (.split 55
        (.collision 5 33 3 55)
        (.split 85
          (.collision 17 25 5 85)
          (.split 74
            (.collision 43 74 37 86)
            (.collision 25 33 11 75)
            (.split 121
              (.collision 11 33 3 121)
              (.collision 61 86 43 122)
              (.collision 33 41 11 123)
              (.collision 31 76 19 124))
            (.collision 7 33 3 77))
          (.collision 29 33 11 87)
          (.collision 11 56 7 88))
        (.collision 19 33 11 57)
        (.split 74
          (.collision 37 58 29 74)
          (.collision 25 33 11 75)
          (.split 121
            (.collision 11 33 3 121)
            (.collision 58 61 29 122)
            (.collision 33 41 11 123)
            (.collision 31 76 19 124))
          (.collision 7 33 3 77)))
      (.split 55
        (.collision 11 25 5 55)
        (.split 85
          (.collision 5 34 2 85)
          (.collision 34 43 17 86)
          (.split 93
            (.collision 31 87 29 93)
            (.collision 34 47 17 94)
            (.collision 19 25 5 95)
            (.split 62
              (.collision 31 34 17 62)
              (.split 115
                (.collision 23 25 5 115)
                (.split 122
                  (.collision 34 61 17 122)
                  (.collision 41 87 29 123)
                  (.collision 31 116 29 124)
                  (.collision 25 25 5 125))
                (.collision 13 63 7 117)
                (.collision 34 59 17 118))
              (.collision 3 64 2 96)
              (.collision 13 25 5 65)))
          (.collision 11 56 7 88))
        (.split 85
          (.collision 5 34 2 85)
          (.collision 34 43 17 86)
          (.collision 29 57 19 87)
          (.split 93
            (.collision 31 57 19 93)
            (.collision 34 47 17 94)
            (.collision 5 57 3 95)
            (.split 62
              (.collision 31 34 17 62)
              (.split 115
                (.collision 23 25 5 115)
                (.split 122
                  (.collision 34 61 17 122)
                  (.collision 41 57 19 123)
                  (.collision 31 116 29 124)
                  (.collision 25 25 5 125))
                (.collision 13 63 7 117)
                (.collision 34 59 17 118))
              (.collision 3 64 2 96)
              (.collision 13 25 5 65))))
        (.collision 29 34 17 58))
      (.collision 7 25 5 35))
    (.split 62
      (.collision 26 31 13 62)
      (.split 115
        (.split 32
          (.split 55
            (.collision 23 55 11 115)
            (.split 85
              (.collision 23 85 17 115)
              (.collision 26 43 13 86)
              (.split 93
                (.collision 31 87 29 93)
                (.collision 26 47 13 94)
                (.collision 23 95 19 115)
                (.collision 32 87 29 96))
              (.collision 11 56 7 88))
            (.split 93
              (.collision 31 57 19 93)
              (.collision 26 47 13 94)
              (.collision 5 57 3 95)
              (.collision 32 57 19 96))
            (.collision 26 29 13 58))
          (.split 55
            (.collision 5 33 3 55)
            (.split 85
              (.collision 23 85 17 115)
              (.collision 26 43 13 86)
              (.collision 29 33 11 87)
              (.collision 11 56 7 88))
            (.collision 19 33 11 57)
            (.collision 26 29 13 58))
          (.collision 17 26 13 34)
          (.collision 23 35 7 115))
        (.split 74
          (.collision 26 37 13 74)
          (.split 122
            (.collision 26 61 13 122)
            (.split 32
              (.split 93
                (.collision 41 93 31 123)
                (.collision 26 47 13 94)
                (.split 55
                  (.collision 19 55 11 95)
                  (.split 85
                    (.collision 19 85 17 95)
                    (.collision 26 43 13 86)
                    (.collision 41 87 29 123)
                    (.collision 11 56 7 88))
                  (.collision 5 57 3 95)
                  (.collision 26 29 13 58))
                (.collision 41 96 32 123))
              (.collision 33 41 11 123)
              (.collision 17 26 13 34)
              (.split 55
                (.collision 11 35 7 55)
                (.split 85
                  (.collision 17 35 7 85)
                  (.collision 26 43 13 86)
                  (.collision 41 87 29 123)
                  (.collision 11 56 7 88))
                (.collision 41 57 19 123)
                (.collision 26 29 13 58)))
            (.collision 31 116 29 124)
            (.collision 5 75 3 125))
          (.collision 29 76 19 116)
          (.split 32
            (.split 121
              (.collision 11 77 7 121)
              (.collision 26 61 13 122)
              (.split 55
                (.collision 7 55 5 77)
                (.split 85
                  (.split 93
                    (.collision 41 93 31 123)
                    (.collision 26 47 13 94)
                    (.collision 19 85 17 95)
                    (.collision 41 96 32 123))
                  (.collision 26 43 13 86)
                  (.collision 41 87 29 123)
                  (.collision 11 56 7 88))
                (.collision 41 57 19 123)
                (.collision 26 29 13 58))
              (.collision 31 116 29 124))
            (.collision 7 33 3 77)
            (.collision 17 26 13 34)
            (.collision 11 35 5 77)))
        (.collision 13 63 7 117)
        (.collision 26 59 13 118))
      (.split 32
        (.collision 26 32 13 64)
        (.split 55
          (.collision 5 33 3 55)
          (.split 85
            (.split 93
              (.collision 31 33 11 93)
              (.collision 26 47 13 94)
              (.collision 19 85 17 95)
              (.collision 3 64 2 96))
            (.collision 26 43 13 86)
            (.collision 29 33 11 87)
            (.collision 11 56 7 88))
          (.collision 19 33 11 57)
          (.collision 26 29 13 58))
        (.collision 17 26 13 34)
        (.split 93
          (.split 55
            (.collision 11 35 7 55)
            (.split 85
              (.collision 17 35 7 85)
              (.collision 26 43 13 86)
              (.collision 31 87 29 93)
              (.collision 11 56 7 88))
            (.collision 31 57 19 93)
            (.collision 26 29 13 58))
          (.collision 26 47 13 94)
          (.collision 19 35 7 95)
          (.collision 3 64 2 96)))
      (.collision 5 26 2 65))
    (.split 62
      (.split 93
        (.collision 3 62 2 93)
        (.collision 47 62 31 94)
        (.split 55
          (.collision 19 55 11 95)
          (.split 85
            (.collision 19 85 17 95)
            (.collision 43 62 31 86)
            (.split 32
              (.split 115
                (.collision 23 95 19 115)
                (.split 121
                  (.split 74
                    (.collision 37 62 31 74)
                    (.split 122
                      (.collision 61 62 31 122)
                      (.collision 41 87 29 123)
                      (.collision 31 116 29 124)
                      (.collision 5 75 3 125))
                    (.collision 29 76 19 116)
                    (.collision 11 77 7 121))
                  (.collision 61 62 31 122)
                  (.collision 41 87 29 123)
                  (.collision 31 116 29 124))
                (.collision 13 27 3 117)
                (.collision 59 62 31 118))
              (.collision 29 33 11 87)
              (.collision 31 34 17 62)
              (.collision 19 35 7 95))
            (.collision 11 56 7 88))
          (.collision 5 57 3 95)
          (.collision 31 58 29 62))
        (.split 115
          (.split 32
            (.split 55
              (.collision 23 55 11 115)
              (.split 85
                (.collision 23 85 17 115)
                (.collision 43 62 31 86)
                (.collision 32 87 29 96)
                (.collision 11 56 7 88))
              (.collision 32 57 19 96)
              (.collision 31 58 29 62))
            (.split 121
              (.collision 11 33 3 121)
              (.collision 61 62 31 122)
              (.collision 33 41 11 123)
              (.collision 62 62 31 124))
            (.collision 31 34 17 62)
            (.collision 23 35 7 115))
          (.split 74
            (.collision 37 62 31 74)
            (.split 122
              (.collision 61 62 31 122)
              (.split 32
                (.collision 41 96 32 123)
                (.collision 33 41 11 123)
                (.collision 31 34 17 62)
                (.split 55
                  (.collision 11 35 7 55)
                  (.split 85
                    (.collision 17 35 7 85)
                    (.collision 43 62 31 86)
                    (.collision 41 87 29 123)
                    (.collision 11 56 7 88))
                  (.collision 41 57 19 123)
                  (.collision 31 58 29 62)))
              (.collision 31 116 29 124)
              (.collision 5 75 3 125))
            (.collision 29 76 19 116)
            (.split 32
              (.split 121
                (.collision 11 77 7 121)
                (.collision 61 62 31 122)
                (.collision 41 96 32 123)
                (.collision 31 116 29 124))
              (.collision 7 33 3 77)
              (.collision 31 34 17 62)
              (.collision 11 35 5 77)))
          (.collision 13 27 3 117)
          (.collision 59 62 31 118)))
      (.collision 7 27 3 63)
      (.split 93
        (.split 32
          (.split 55
            (.split 85
              (.collision 17 55 11 85)
              (.collision 43 64 32 86)
              (.collision 31 87 29 93)
              (.split 115
                (.collision 23 55 11 115)
                (.split 121
                  (.collision 11 55 5 121)
                  (.collision 61 64 32 122)
                  (.collision 41 93 31 123)
                  (.collision 31 116 29 124))
                (.collision 13 27 3 117)
                (.collision 59 64 32 118)))
            (.split 85
              (.split 115
                (.collision 23 85 17 115)
                (.split 121
                  (.split 74
                    (.collision 37 64 32 74)
                    (.split 122
                      (.collision 61 64 32 122)
                      (.collision 41 93 31 123)
                      (.collision 31 116 29 124)
                      (.collision 5 75 3 125))
                    (.collision 29 76 19 116)
                    (.collision 11 77 7 121))
                  (.collision 61 64 32 122)
                  (.collision 41 93 31 123)
                  (.collision 31 116 29 124))
                (.collision 13 27 3 117)
                (.collision 59 64 32 118))
              (.collision 43 64 32 86)
              (.collision 31 87 29 93)
              (.collision 11 56 7 88))
            (.collision 31 57 19 93)
            (.collision 32 58 29 64))
          (.collision 31 33 11 93)
          (.split 85
            (.collision 5 34 2 85)
            (.collision 34 43 17 86)
            (.collision 31 87 29 93)
            (.split 55
              (.split 115
                (.collision 23 55 11 115)
                (.split 121
                  (.collision 11 55 5 121)
                  (.collision 34 61 17 122)
                  (.collision 41 93 31 123)
                  (.collision 31 116 29 124))
                (.collision 13 27 3 117)
                (.collision 34 59 17 118))
              (.collision 11 56 7 88)
              (.collision 31 57 19 93)
              (.collision 29 34 17 58)))
          (.split 55
            (.collision 11 35 7 55)
            (.split 85
              (.collision 17 35 7 85)
              (.split 115
                (.collision 23 35 7 115)
                (.split 74
                  (.collision 43 74 37 86)
                  (.split 122
                    (.collision 61 86 43 122)
                    (.collision 41 93 31 123)
                    (.collision 31 116 29 124)
                    (.collision 5 75 3 125))
                  (.collision 29 76 19 116)
                  (.collision 11 35 5 77))
                (.collision 13 27 3 117)
                (.collision 59 86 43 118))
              (.collision 31 87 29 93)
              (.collision 11 56 7 88))
            (.collision 31 57 19 93)
            (.split 115
              (.collision 23 35 7 115)
              (.collision 58 58 29 116)
              (.collision 13 27 3 117)
              (.collision 58 59 29 118))))
        (.split 32
          (.collision 47 64 32 94)
          (.split 55
            (.collision 5 33 3 55)
            (.split 85
              (.split 115
                (.collision 23 85 17 115)
                (.split 121
                  (.collision 11 33 3 121)
                  (.collision 61 94 47 122)
                  (.collision 33 41 11 123)
                  (.collision 31 116 29 124))
                (.collision 13 27 3 117)
                (.collision 59 94 47 118))
              (.collision 47 86 43 94)
              (.collision 29 33 11 87)
              (.collision 11 56 7 88))
            (.collision 19 33 11 57)
            (.collision 47 58 29 94))
          (.collision 34 47 17 94)
          (.split 115
            (.collision 23 35 7 115)
            (.split 74
              (.collision 47 74 37 94)
              (.split 122
                (.collision 61 94 47 122)
                (.split 55
                  (.collision 11 35 7 55)
                  (.split 85
                    (.collision 17 35 7 85)
                    (.collision 47 86 43 94)
                    (.collision 41 87 29 123)
                    (.collision 11 56 7 88))
                  (.collision 41 57 19 123)
                  (.collision 47 58 29 94))
                (.collision 31 116 29 124)
                (.collision 5 75 3 125))
              (.collision 29 76 19 116)
              (.collision 11 35 5 77))
            (.collision 13 27 3 117)
            (.collision 59 94 47 118)))
        (.split 55
          (.collision 19 55 11 95)
          (.split 85
            (.collision 19 85 17 95)
            (.split 32
              (.collision 43 64 32 86)
              (.split 115
                (.collision 23 95 19 115)
                (.split 121
                  (.collision 11 33 3 121)
                  (.collision 61 86 43 122)
                  (.collision 33 41 11 123)
                  (.collision 31 116 29 124))
                (.collision 13 27 3 117)
                (.collision 59 86 43 118))
              (.collision 34 43 17 86)
              (.collision 19 35 7 95))
            (.split 32
              (.split 115
                (.collision 23 95 19 115)
                (.split 121
                  (.split 74
                    (.collision 37 64 32 74)
                    (.split 122
                      (.collision 61 64 32 122)
                      (.collision 41 87 29 123)
                      (.collision 31 116 29 124)
                      (.collision 5 75 3 125))
                    (.collision 29 76 19 116)
                    (.collision 11 77 7 121))
                  (.collision 61 64 32 122)
                  (.collision 41 87 29 123)
                  (.collision 31 116 29 124))
                (.collision 13 27 3 117)
                (.collision 59 64 32 118))
              (.collision 29 33 11 87)
              (.split 115
                (.collision 23 95 19 115)
                (.split 121
                  (.split 74
                    (.collision 34 37 17 74)
                    (.split 122
                      (.collision 34 61 17 122)
                      (.collision 41 87 29 123)
                      (.collision 31 116 29 124)
                      (.collision 5 75 3 125))
                    (.collision 29 76 19 116)
                    (.collision 11 77 7 121))
                  (.collision 34 61 17 122)
                  (.collision 41 87 29 123)
                  (.collision 31 116 29 124))
                (.collision 13 27 3 117)
                (.collision 34 59 17 118))
              (.collision 19 35 7 95))
            (.collision 11 56 7 88))
          (.collision 5 57 3 95)
          (.split 115
            (.collision 23 95 19 115)
            (.collision 58 58 29 116)
            (.collision 13 27 3 117)
            (.collision 58 59 29 118)))
        (.collision 3 64 2 96))
      (.split 115
        (.collision 23 65 13 115)
        (.split 55
          (.collision 13 55 11 65)
          (.split 85
            (.collision 17 65 13 85)
            (.split 32
              (.split 74
                (.collision 43 74 37 86)
                (.split 122
                  (.collision 61 86 43 122)
                  (.split 93
                    (.collision 41 93 31 123)
                    (.collision 47 86 43 94)
                    (.collision 19 65 13 95)
                    (.collision 41 96 32 123))
                  (.collision 31 116 29 124)
                  (.collision 5 75 3 125))
                (.collision 29 76 19 116)
                (.split 121
                  (.collision 11 77 7 121)
                  (.collision 61 86 43 122)
                  (.split 93
                    (.collision 41 93 31 123)
                    (.collision 47 86 43 94)
                    (.collision 19 65 13 95)
                    (.collision 41 96 32 123))
                  (.collision 31 116 29 124)))
              (.split 121
                (.collision 11 33 3 121)
                (.collision 61 86 43 122)
                (.collision 33 41 11 123)
                (.collision 31 116 29 124))
              (.collision 34 43 17 86)
              (.collision 13 35 7 65))
            (.split 32
              (.split 93
                (.collision 31 87 29 93)
                (.split 121
                  (.split 74
                    (.collision 47 74 37 94)
                    (.split 122
                      (.collision 61 94 47 122)
                      (.collision 41 87 29 123)
                      (.collision 31 116 29 124)
                      (.collision 5 75 3 125))
                    (.collision 29 76 19 116)
                    (.collision 11 77 7 121))
                  (.collision 61 94 47 122)
                  (.collision 41 87 29 123)
                  (.collision 31 116 29 124))
                (.collision 19 65 13 95)
                (.collision 32 87 29 96))
              (.collision 29 33 11 87)
              (.split 93
                (.collision 31 87 29 93)
                (.collision 34 47 17 94)
                (.collision 19 65 13 95)
                (.split 121
                  (.split 74
                    (.collision 34 37 17 74)
                    (.split 122
                      (.collision 34 61 17 122)
                      (.collision 41 87 29 123)
                      (.collision 31 116 29 124)
                      (.collision 5 75 3 125))
                    (.collision 29 76 19 116)
                    (.collision 11 77 7 121))
                  (.collision 34 61 17 122)
                  (.collision 41 87 29 123)
                  (.collision 31 116 29 124)))
              (.collision 13 35 7 65))
            (.collision 11 56 7 88))
          (.split 32
            (.split 93
              (.collision 31 57 19 93)
              (.split 85
                (.collision 17 65 13 85)
                (.collision 47 86 43 94)
                (.collision 29 57 19 87)
                (.split 121
                  (.split 74
                    (.collision 47 74 37 94)
                    (.split 122
                      (.collision 61 94 47 122)
                      (.collision 41 57 19 123)
                      (.collision 31 116 29 124)
                      (.collision 5 75 3 125))
                    (.collision 29 76 19 116)
                    (.collision 11 77 7 121))
                  (.collision 61 94 47 122)
                  (.collision 41 57 19 123)
                  (.collision 31 116 29 124)))
              (.collision 5 57 3 95)
              (.collision 32 57 19 96))
            (.collision 19 33 11 57)
            (.split 85
              (.collision 5 34 2 85)
              (.collision 34 43 17 86)
              (.collision 29 57 19 87)
              (.split 93
                (.collision 31 57 19 93)
                (.collision 34 47 17 94)
                (.collision 5 57 3 95)
                (.split 121
                  (.split 74
                    (.collision 34 37 17 74)
                    (.split 122
                      (.collision 34 61 17 122)
                      (.collision 41 57 19 123)
                      (.collision 31 116 29 124)
                      (.collision 5 75 3 125))
                    (.collision 29 76 19 116)
                    (.collision 11 77 7 121))
                  (.collision 34 61 17 122)
                  (.collision 41 57 19 123)
                  (.collision 31 116 29 124))))
            (.collision 13 35 7 65))
          (.collision 58 58 29 116))
        (.collision 13 27 3 117)
        (.split 32
          (.split 55
            (.collision 13 55 11 65)
            (.split 85
              (.collision 17 65 13 85)
              (.collision 59 86 43 118)
              (.split 93
                (.collision 31 87 29 93)
                (.collision 59 94 47 118)
                (.collision 19 65 13 95)
                (.collision 32 87 29 96))
              (.collision 11 56 7 88))
            (.split 93
              (.collision 31 57 19 93)
              (.collision 59 94 47 118)
              (.collision 5 57 3 95)
              (.collision 32 57 19 96))
            (.collision 58 59 29 118))
          (.split 55
            (.collision 5 33 3 55)
            (.split 85
              (.collision 17 65 13 85)
              (.collision 59 86 43 118)
              (.collision 29 33 11 87)
              (.collision 11 56 7 88))
            (.collision 19 33 11 57)
            (.collision 58 59 29 118))
          (.collision 34 59 17 118)
          (.collision 13 35 7 65))))
    (.split 74
      (.split 55
        (.split 32
          (.split 62
            (.collision 37 62 31 74)
            (.split 115
              (.collision 23 55 11 115)
              (.collision 28 29 7 116)
              (.collision 13 63 7 117)
              (.collision 59 74 37 118))
            (.collision 37 64 32 74)
            (.collision 13 55 11 65))
          (.collision 5 33 3 55)
          (.collision 34 37 17 74)
          (.collision 11 35 7 55))
        (.collision 37 56 28 74)
        (.split 93
          (.collision 31 57 19 93)
          (.collision 47 74 37 94)
          (.collision 5 57 3 95)
          (.split 32
            (.collision 32 57 19 96)
            (.collision 19 33 11 57)
            (.collision 34 37 17 74)
            (.split 62
              (.collision 37 62 31 74)
              (.split 115
                (.collision 23 35 7 115)
                (.collision 28 29 7 116)
                (.collision 13 63 7 117)
                (.collision 59 74 37 118))
              (.collision 3 64 2 96)
              (.collision 13 35 7 65))))
        (.collision 37 58 29 74))
      (.split 122
        (.split 55
          (.split 32
            (.split 62
              (.collision 61 62 31 122)
              (.split 115
                (.collision 23 55 11 115)
                (.collision 28 29 7 116)
                (.collision 13 63 7 117)
                (.collision 61 118 59 122))
              (.collision 61 64 32 122)
              (.collision 13 55 11 65))
            (.collision 5 33 3 55)
            (.collision 34 61 17 122)
            (.collision 11 35 7 55))
          (.collision 56 61 28 122)
          (.split 93
            (.collision 31 57 19 93)
            (.collision 61 94 47 122)
            (.collision 5 57 3 95)
            (.split 32
              (.collision 32 57 19 96)
              (.collision 19 33 11 57)
              (.collision 34 61 17 122)
              (.split 62
                (.collision 61 62 31 122)
                (.split 115
                  (.collision 23 35 7 115)
                  (.collision 28 29 7 116)
                  (.collision 13 63 7 117)
                  (.collision 61 118 59 122))
                (.collision 3 64 2 96)
                (.collision 13 35 7 65))))
          (.collision 58 61 29 122))
        (.split 32
          (.split 93
            (.collision 41 93 31 123)
            (.split 55
              (.split 62
                (.collision 47 62 31 94)
                (.split 115
                  (.collision 23 55 11 115)
                  (.collision 28 29 7 116)
                  (.collision 13 63 7 117)
                  (.collision 59 94 47 118))
                (.collision 47 64 32 94)
                (.collision 13 55 11 65))
              (.collision 47 56 28 94)
              (.collision 41 57 19 123)
              (.collision 47 58 29 94))
            (.split 55
              (.collision 19 55 11 95)
              (.split 85
                (.collision 19 85 17 95)
                (.collision 43 56 28 86)
                (.collision 41 87 29 123)
                (.collision 11 56 7 88))
              (.collision 5 57 3 95)
              (.split 62
                (.collision 31 58 29 62)
                (.split 115
                  (.collision 23 95 19 115)
                  (.collision 28 29 7 116)
                  (.collision 13 63 7 117)
                  (.collision 58 59 29 118))
                (.collision 32 58 29 64)
                (.collision 19 65 13 95)))
            (.collision 41 96 32 123))
          (.collision 33 41 11 123)
          (.split 55
            (.split 85
              (.collision 5 34 2 85)
              (.collision 34 43 17 86)
              (.collision 41 87 29 123)
              (.split 93
                (.collision 41 93 31 123)
                (.collision 34 47 17 94)
                (.collision 19 55 11 95)
                (.split 62
                  (.collision 31 34 17 62)
                  (.split 115
                    (.collision 23 55 11 115)
                    (.collision 28 29 7 116)
                    (.collision 13 63 7 117)
                    (.collision 34 59 17 118))
                  (.collision 3 64 2 96)
                  (.collision 13 55 11 65))))
            (.collision 28 34 17 56)
            (.collision 41 57 19 123)
            (.collision 29 34 17 58))
          (.split 55
            (.collision 11 35 7 55)
            (.split 85
              (.collision 17 35 7 85)
              (.collision 43 56 28 86)
              (.collision 41 87 29 123)
              (.collision 11 56 7 88))
            (.collision 41 57 19 123)
            (.split 85
              (.collision 17 35 7 85)
              (.collision 43 58 29 86)
              (.collision 3 58 2 87)
              (.split 93
                (.collision 41 93 31 123)
                (.collision 47 58 29 94)
                (.collision 19 35 7 95)
                (.split 62
                  (.collision 31 58 29 62)
                  (.split 115
                    (.collision 23 35 7 115)
                    (.collision 28 29 7 116)
                    (.collision 13 63 7 117)
                    (.collision 58 59 29 118))
                  (.collision 3 64 2 96)
                  (.collision 13 35 7 65))))))
        (.collision 28 31 7 124)
        (.collision 5 75 3 125))
      (.collision 19 28 7 76)
      (.split 32
        (.split 121
          (.collision 11 77 7 121)
          (.split 55
            (.collision 7 55 5 77)
            (.collision 56 61 28 122)
            (.split 93
              (.collision 31 57 19 93)
              (.collision 61 94 47 122)
              (.collision 5 57 3 95)
              (.collision 32 57 19 96))
            (.collision 58 61 29 122))
          (.split 55
            (.collision 7 55 5 77)
            (.split 85
              (.split 93
                (.collision 41 93 31 123)
                (.collision 47 56 28 94)
                (.collision 19 85 17 95)
                (.collision 41 96 32 123))
              (.collision 43 56 28 86)
              (.collision 41 87 29 123)
              (.collision 11 56 7 88))
            (.collision 41 57 19 123)
            (.split 85
              (.split 93
                (.collision 41 93 31 123)
                (.collision 47 58 29 94)
                (.collision 19 85 17 95)
                (.collision 41 96 32 123))
              (.collision 43 58 29 86)
              (.collision 3 58 2 87)
              (.collision 32 77 28 88)))
          (.collision 28 31 7 124))
        (.collision 7 33 3 77)
        (.split 55
          (.collision 7 55 5 77)
          (.collision 28 34 17 56)
          (.split 121
            (.collision 11 77 7 121)
            (.collision 34 61 17 122)
            (.collision 41 57 19 123)
            (.collision 28 31 7 124))
          (.collision 29 34 17 58))
        (.collision 11 35 5 77)))

set_option maxRecDepth 20000 in
set_option maxHeartbeats 0 in
theorem ten_windows_infeasible : ¬ ∃ s, admissible 126 4 (primes 126) tenStarts s := by
  rintro ⟨s, hs⟩
  have pins : pinned126.toFinset = primes 126 := by decide +kernel
  have starts : starts126.toFinset = tenStarts := by decide +kernel
  refine windowRefutation_sound starts126 s ?_ hs.2.2.2.1 upper126 pinned126 ?_ ?_
  · intro x hx
    apply hs.2.2.2.2 x
    rw [← starts]
    exact List.mem_toFinset.mpr hx
  · intro x hx
    apply hs.2.2.1
    rw [← pins]
    exact List.mem_toFinset.mpr hx
  · decide +kernel

end GarpFV.IMP002

namespace GarpFV.IMP002

theorem h126_infeasible : ¬ feasible 126 4 (primes 126) := by
  rintro ⟨_, s, hs⟩
  apply ten_windows_infeasible
  have subset : tenStarts ⊆ interiorStarts 126 4 := by decide +kernel
  exact ⟨s, hs.1, hs.2.1, hs.2.2.1, hs.2.2.2.1, fun start hit => hs.2.2.2.2 start (subset hit)⟩

end GarpFV.IMP002
