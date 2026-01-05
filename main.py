import base64
import streamlit as st
from PIL import Image

import subprocess
import tempfile
import os

def start_animation_process(images, output="script-output.webm", show_image_duration=2.0, fade_animation_duration=0.3, no_loop=True, transition = "fade"):
    if len(images) < 2:
        raise ValueError("At least two images are required to create a animation.")

    input_args = []
    for i, img in enumerate(images):
        if (no_loop and i == 0) or (no_loop and i == len(images) - 1):
            input_args.extend(["-loop", "1", "-t", str(show_image_duration / 2), "-i", img])
            continue

        input_args.extend(["-loop", "1", "-t", str(show_image_duration), "-i", img])

    filter_parts = []
    prev_label = "[0:v]"

    initial_offset = 0
    if no_loop:
      initial_offset = show_image_duration / 2

    transitions = []
    for i in range(1, len(images)):
        next_input = f"[{i}:v]"
        out_label = f"[v{i}]"

        current_offset = show_image_duration
        
        # offset = i * (show_image_duration - fade_animation_duration) - initial_offset
        # count offset by incrementing from previous offset
        if i == 1:
            offset = initial_offset + current_offset - fade_animation_duration
        else:
            offset += current_offset - fade_animation_duration


        filter_parts.append(
            f"{prev_label}{next_input}xfade=transition={transition}:duration={fade_animation_duration}:offset={offset}{out_label}"
        )
        prev_label = out_label

        transitions.append((prev_label, offset + current_offset / 2, images[i]))


    full_filter = "; ".join(filter_parts) + f"; {prev_label}fps=24,scale=800:-1[final]"

    if output.endswith(".webp"):
      cmd = [
          "ffmpeg", "-y",
          *input_args,
          "-filter_complex", full_filter,
          "-map", "[final]",
          "-c:v", "libwebp",
          "-lossless", "0",
          "-q:a", "75",
          "-compression_level", "6",
          "-loop", "0",
          output
      ]
    elif output.endswith("webm"):
      cmd = [
          "ffmpeg", "-y",
          *input_args,
          "-filter_complex", full_filter,
          "-map", "[final]",
          "-c:v", "libvpx-vp9",
          "-b:v", "0",
          "-crf", "30",
          "-pix_fmt", "yuv420p",
          output
      ]

    print("Executing Command:\n", " ".join(cmd))

    # bufsize=1 forces line-buffering
    process = subprocess.Popen(
        cmd, 
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1
    )

    return process

import streamlit as st

st.set_page_config(page_title="Webp animation", layout="wide")

# Inicjalizacja listy obrazów w sesji
if 'uploaded_images' not in st.session_state:
    st.session_state.uploaded_images = []


# Inicjalizacja listy obrazów w sesji
if 'discarded_images' not in st.session_state:
    st.session_state.discarded_images = set()

if 'result_path' not in st.session_state:
    st.session_state.result_path = None

if 'result_data' not in st.session_state:
    st.session_state.result_data = None

st.title("FrameFlow")

def clear_results():
    st.session_state.uploaded_images = []
    st.session_state.discarded_images = set()
    st.session_state.result_path = None
    st.session_state.result_data = None

generation_type = st.selectbox(
    "Typ generowanej animacji",
    (".webm", ".webp"),
    on_change=clear_results
)

show_image_duration = st.slider(
    "Czas wyświetlania pojedynczego obrazu (sekundy)",
    min_value=0.5,
    max_value=4.0,
    value=2.0,
    step=0.1,
)

fade_animation_duration = st.slider(
    "Czas przejścia między obrazami (sekundy)",
    min_value=0.1,
    max_value=1.0,
    value=0.3,
    step=0.05,
)

no_loop = st.checkbox(
    "Brak zapętlenia na początku i końcu animacji",
    value=False,
)

st.markdown("""
<style>
        .st-key-file_uploader>div>div {
            display: none;
        }
</style>
""", unsafe_allow_html=True)

# Widget do uploadu
uploaded_files = st.file_uploader(
    "Wybierz obrazy...", 
    type=['png', 'jpg', 'jpeg'], 
    accept_multiple_files=True,
    key="file_uploader"
)

default_transition = st.selectbox(
    "Wybierz domyślną animację do wgrania",
    ("fade", "wipeleft", "wiperight", "wipeup", "wipedown", "slideleft", "slideright", "slideup", "slidedown", "circlecrop", "rectcrop", "distance", "fadeblack", "fadewhite"),
)

# Logika dodawania plików do listy (unikamy duplikatów po nazwie)
if uploaded_files:
    for idx, file in enumerate(uploaded_files):
        img = Image.open(file)
        content_hash = hash((img.tobytes(), idx)).__str__()

        if content_hash in [img['hash'] for img in st.session_state.uploaded_images]:
            continue
        
        if content_hash in st.session_state.discarded_images:
            continue
        
        st.session_state.uploaded_images.append({
            "hash": content_hash,
            "name": file.name,
            "content": img
        })

# Wyświetlanie listy i galerii
if st.session_state.uploaded_images:
    st.write(f"Liczba obrazów: {len(st.session_state.uploaded_images)}")
    
    # Tworzenie siatki (grid)
    cols = st.columns(4)
    
    for idx, img_data in enumerate(st.session_state.uploaded_images):
        col = cols[idx % 4]
        with col:
            st.image(img_data['content'], caption=img_data['name'], use_container_width=True)
            # centering div
            col1, col2, col3 = st.columns(3)
            col4, col5, _ = st.columns(3)
            with col1:
                if st.button(f"Do przodu", key=f"up_{idx}", width="stretch"):
                    if idx > 0:
                        st.session_state.uploaded_images[idx], st.session_state.uploaded_images[idx - 1] = st.session_state.uploaded_images[idx - 1], st.session_state.uploaded_images[idx]
                        st.rerun()
            with col2:
                if st.button(f"Usuń", key=f"del_{idx}", width="stretch"):
                    st.session_state.discarded_images.add(st.session_state.uploaded_images[idx]['hash'])
                    st.session_state.uploaded_images.pop(idx)
                    st.rerun()
            
            with col3:
                if st.button(f"Do tyłu", key=f"down_{idx}", width="stretch"):
                    if idx < len(st.session_state.uploaded_images) - 1:
                        st.session_state.uploaded_images[idx], st.session_state.uploaded_images[idx + 1] = st.session_state.uploaded_images[idx + 1], st.session_state.uploaded_images[idx]
                        st.rerun()
            with col4:
                if st.button(f"Powiel", key=f"duplicate_{idx}", width="stretch"):
                    st.session_state.uploaded_images.insert(idx + 1, st.session_state.uploaded_images[idx].copy())
                    st.rerun()
            
    if st.session_state.uploaded_images.__len__() > 1:
        if st.button("Utwórz animację", ):
            st.session_state.result_path = None
            with tempfile.TemporaryDirectory() as temp_dir:
                image_paths = []

                for idx, img_data in enumerate(st.session_state.uploaded_images):
                    path = os.path.join(temp_dir, img_data['hash'] + '.png')
                    img_data['content'].save(path)
                    image_paths.append(path)

                log_history = []


                with st.status("Creating animation...", expanded=True) as status:
                    with st.container(height=400):
                        full_log_st = st.code("", language="bash")
                        try:
                            with tempfile.NamedTemporaryFile(suffix=generation_type, delete=False) as tmp_video:
                                output_video_path = tmp_video.name

                            process = start_animation_process(
                                image_paths,
                                output=output_video_path,
                                show_image_duration=show_image_duration,
                                fade_animation_duration=fade_animation_duration,
                                no_loop=no_loop,
                                transition=default_transition,
                            )
                            

                            for line in process.stdout:
                                log_history.append(line)
                                full_log_st.text("".join(log_history))
                            
                            process.wait()

                            with open(output_video_path, "rb") as f:
                                st.session_state.result_data = f.read()

                            status.update(label="Animation complete!", state="complete", expanded=False)
                            st.success(f"Animacja utworzona jako animation{generation_type}") 
                            st.session_state.result_path = output_video_path

                        except Exception as e:
                            st.error(f"Wystąpił błąd podczas tworzenia animacji: {e}")
                        finally:
                            os.remove(output_video_path)

else:
    st.info("Lista jest pusta. Wgraj pliki powyżej.")


if st.session_state.result_path:
    # centering div
    col1, col2, col3 = st.columns(3)

    with col1:
        st.write(' ')

    with st.container():
        if generation_type == ".webp":
            st.markdown("""
            <img src="data:image/webp;base64,{0}" alt="Wynikowa animacja WebP" style="width: 100%; height: auto;">
                        """.format(base64.b64encode(st.session_state.result_data).decode("utf-8")), unsafe_allow_html=True
            )
            # st.image(st.session_state.result_data, caption="Wynikowa animacja WebP", use_container_width=True, output_format="WEBP")
        elif generation_type == ".webm":
            st.video(st.session_state.result_data, autoplay=True, format="video/webm")

        st.download_button(
            label="Pobierz animację",
            data=st.session_state.result_data,
            file_name=f"animation{generation_type}",
            mime="image/webp" if generation_type == ".webp" else "video/webm"
        )

    with col3:
        st.write(' ')
